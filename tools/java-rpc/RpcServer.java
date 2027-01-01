package langserve;

import java.io.*;
import java.lang.reflect.Method;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Consumer;
import javax.tools.*;
import com.sun.source.util.JavacTask;
import org.gradle.tooling.*;
import org.gradle.tooling.model.idea.*;

/**
 * Minimal newline-delimited JSON-RPC server running inside a stripped JVM.
 * Redirects System.out to System.err immediately so Gradle/SLF4J logging can
 * never corrupt the JSON-RPC stdout channel.
 *
 * Methods: ping, gradle.model, gradle.compile, javac.process, javac.plugins, jdi.info, shutdown.
 */
public class RpcServer {
    private final Map<String, ProjectConnection> conns = new LinkedHashMap<>();
    private final PrintStream rpcOut;
    private final ScheduledExecutorService timer;
    private ScheduledFuture<?> idleGcTask;
    private static final long IDLE_GC_DELAY_MS = 15000L;

    RpcServer(PrintStream rpcOut) {
        this.rpcOut = rpcOut;
        this.timer = Executors.newSingleThreadScheduledExecutor(r -> {
            Thread t = new Thread(r, "langserve-rpc-timer");
            t.setDaemon(true);
            return t;
        });
    }

    private synchronized void cancelIdleGc() {
        if (idleGcTask != null) {
            idleGcTask.cancel(false);
            idleGcTask = null;
        }
    }

    private synchronized void scheduleIdleGc() {
        cancelIdleGc();
        idleGcTask = timer.schedule(() -> {
            try {
                System.gc();
            } catch (Throwable ignored) {}
        }, IDLE_GC_DELAY_MS, TimeUnit.MILLISECONDS);
    }

    public static void main(String[] args) throws Exception {
        PrintStream rpcOut = new PrintStream(
            new BufferedOutputStream(new FileOutputStream(FileDescriptor.out)),
            true,
            StandardCharsets.UTF_8
        );
        System.setOut(System.err);
        RpcServer server = new RpcServer(rpcOut);
        try {
            server.serve(new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8)));
        } finally {
            server.closeAll();
            server.timer.shutdownNow();
        }
    }

    private void serve(BufferedReader in) throws IOException {
        String line;
        while ((line = in.readLine()) != null) {
            line = line.trim();
            if (line.isEmpty()) continue;
            Object id = Long.valueOf(0);
            try {
                Object parsed = Json.parse(line);
                if (!(parsed instanceof Map<?, ?>)) {
                    respondError(id, "request must be a JSON object");
                    continue;
                }
                @SuppressWarnings("unchecked")
                Map<String, Object> req = (Map<String, Object>) parsed;
                if (req.containsKey("id")) id = req.get("id");
                String method = asString(req.get("method"), "");
                @SuppressWarnings("unchecked")
                Map<String, Object> params = req.get("params") instanceof Map<?, ?>
                    ? (Map<String, Object>) req.get("params")
                    : Collections.emptyMap();

                if ("shutdown".equals(method)) {
                    cancelIdleGc();
                    closeAll();
                    timer.shutdownNow();
                    Map<String, Object> res = new LinkedHashMap<>();
                    res.put("bye", Boolean.TRUE);
                    respondOk(id, res);
                    break;
                }
                cancelIdleGc();
                try {
                    Map<String, Object> res = dispatch(method, params);
                    respondOk(id, res);
                } finally {
                    scheduleIdleGc();
                }
            } catch (Throwable t) {
                respondError(id, describe(t));
            }
        }
    }

    private Map<String, Object> dispatch(String method, Map<String, Object> params) throws Exception {
        switch (method) {
            case "ping": {
                Map<String, Object> res = new LinkedHashMap<>();
                res.put("pong", Boolean.TRUE);
                res.put("javaVersion", System.getProperty("java.version", ""));
                res.put("pid", Long.valueOf(ProcessHandle.current().pid()));
                res.put("capabilities", Arrays.asList("gradle.model", "gradle.action", "gradle.compile", "gradle.diagnose-single-pass", "gradle.cancel", "javac.process", "javac.plugins", "jdi.info"));
                return res;
            }
            case "gradle.model":
                return gradleModel(params);
            case "gradle.compile":
                return gradleCompile(params);
            case "javac.process":
                return javacProcess(params);
            case "javac.plugins":
                return javacPlugins(params);
            case "jdi.info":
                return jdiInfo();
            default:
                throw new IllegalArgumentException("unknown method: " + method);
        }
    }

    private ProjectConnection connect(String dir, String gradleHome) throws IOException {
        File projectDir = new File(dir).getCanonicalFile();
        String homeKey = gradleHome == null ? "" : gradleHome;
        String key = projectDir.getPath() + "\0" + homeKey;
        ProjectConnection existing = conns.get(key);
        if (existing != null) return existing;
        GradleConnector connector = GradleConnector.newConnector().forProjectDirectory(projectDir);
        if (!homeKey.isEmpty()) {
            connector.useInstallation(new File(homeKey));
        }
        ProjectConnection conn = connector.connect();
        conns.put(key, conn);
        return conn;
    }

    private void closeAll() {
        for (ProjectConnection c : conns.values()) {
            try {
                c.close();
            } catch (Throwable ignored) {}
        }
        conns.clear();
    }

    private boolean withTimeout(long timeoutMs, Consumer<CancellationToken> runner) {
        CancellationTokenSource cts = GradleConnector.newCancellationTokenSource();
        AtomicBoolean cancelled = new AtomicBoolean(false);
        ScheduledFuture<?> future = null;
        if (timeoutMs > 0) {
            future = timer.schedule(() -> {
                cancelled.set(true);
                try {
                    cts.cancel();
                } catch (Throwable ignored) {}
            }, timeoutMs, TimeUnit.MILLISECONDS);
        }
        try {
            runner.accept(cts.token());
        } finally {
            if (future != null) future.cancel(false);
        }
        return cancelled.get();
    }

    private Map<String, Object> gradleModel(Map<String, Object> params) throws IOException {
        String dir = asString(params.get("dir"), "");
        if (dir.isEmpty()) throw new IllegalArgumentException("missing dir");
        boolean offline = asBool(params.get("offline"), true);
        boolean diagnose = asBool(params.get("diagnose"), false);
        long timeoutMs = asLong(params.get("timeoutMs"), 0L);
        String initPath = asString(params.get("initPath"), "");
        String gradleHome = asString(params.get("gradleHome"), "");
        File daemonJava = findDaemonJavaHome(asString(params.get("javaHome"), ""));
        String strategy = asString(params.get("strategy"), "init");
        boolean configureOnDemand = asBool(params.get("configureOnDemand"), false);
        List<String> compileTasks = asStringList(params.get("compileTasks"));
        if (compileTasks.isEmpty()) compileTasks = Collections.singletonList("testClasses");

        ProjectConnection conn = connect(dir, gradleHome);
        String facts = "";
        String stderr = "";
        boolean ok = false;
        boolean compileOk = !diagnose;
        boolean timedOut = false;
        String used = strategy;

        if ("action".equals(strategy)) {
            IdeaResult act = queryPhasedBuildAction(conn, offline, configureOnDemand, timeoutMs, daemonJava);
            boolean hasFacts = act.ok && !act.facts.isEmpty()
                && (act.facts.contains("root\t") || act.facts.contains("lang_root\t")
                    || act.facts.contains("jar\t") || act.facts.contains("py_wheel\t"));
            if (hasFacts) {
                facts = act.facts;
                stderr = act.stderr;
                ok = true;
                used = "action";
            } else if (act.timedOut) {
                stderr = act.stderr;
                timedOut = true;
                used = "action";
            } else if (!initPath.isEmpty()) {
                InitResult initRes = runInitModel(conn, initPath, offline, diagnose, configureOnDemand, compileTasks, timeoutMs, daemonJava);
                facts = initRes.facts;
                stderr = initRes.stderr.isEmpty() ? act.stderr : initRes.stderr;
                ok = initRes.ok;
                compileOk = initRes.compileOk;
                timedOut = initRes.timedOut;
                used = initRes.ok ? "init-fallback" : "action";
                if (!ok && !timedOut) {
                    if (act.ok && !act.facts.isEmpty()) {
                        facts = act.facts;
                        ok = true;
                        used = "action";
                    } else {
                        IdeaResult idea = queryIdeaModel(conn, offline, configureOnDemand, timeoutMs, daemonJava);
                        if (idea.ok && !idea.facts.isEmpty()) {
                            facts = idea.facts;
                            ok = true;
                            used = "idea-fallback";
                        } else {
                            if (idea.timedOut) timedOut = true;
                            if (stderr.isEmpty()) stderr = idea.stderr;
                        }
                    }
                }
            } else if (act.ok && !act.facts.isEmpty()) {
                facts = act.facts;
                stderr = act.stderr;
                ok = true;
                used = "action";
            } else {
                IdeaResult idea = queryIdeaModel(conn, offline, configureOnDemand, timeoutMs, daemonJava);
                facts = idea.facts;
                stderr = idea.stderr.isEmpty() ? act.stderr : idea.stderr;
                ok = idea.ok;
                timedOut = idea.timedOut;
                used = idea.ok ? "idea-fallback" : "action";
            }
        } else if ("init".equals(strategy) && !initPath.isEmpty()) {
            InitResult initRes = runInitModel(conn, initPath, offline, diagnose, configureOnDemand, compileTasks, timeoutMs, daemonJava);
            facts = initRes.facts;
            stderr = initRes.stderr;
            ok = initRes.ok;
            compileOk = initRes.compileOk;
            timedOut = initRes.timedOut;
            if (!ok && !timedOut) {
                IdeaResult idea = queryIdeaModel(conn, offline, configureOnDemand, timeoutMs, daemonJava);
                if (idea.ok && !idea.facts.isEmpty()) {
                    facts = idea.facts;
                    ok = true;
                    used = "idea-fallback";
                } else {
                    if (idea.timedOut) timedOut = true;
                    if (stderr.isEmpty()) stderr = idea.stderr;
                }
            }
        } else {
            IdeaResult idea = queryIdeaModel(conn, offline, configureOnDemand, timeoutMs, daemonJava);
            facts = idea.facts;
            stderr = idea.stderr;
            ok = idea.ok;
            timedOut = idea.timedOut;
            used = "idea";
        }

        Map<String, Object> res = new LinkedHashMap<>();
        res.put("facts", facts);
        res.put("stderr", stderr);
        res.put("ok", Boolean.valueOf(ok));
        res.put("compileOk", Boolean.valueOf(compileOk));
        res.put("timedOut", Boolean.valueOf(timedOut));
        res.put("strategyUsed", used);
        return res;
    }

    private static final class InitResult {
        final String facts;
        final String stderr;
        final boolean ok;
        final boolean compileOk;
        final boolean timedOut;
        InitResult(String facts, String stderr, boolean ok, boolean compileOk, boolean timedOut) {
            this.facts = facts;
            this.stderr = stderr;
            this.ok = ok;
            this.compileOk = compileOk;
            this.timedOut = timedOut;
        }
    }

    private InitResult runInitModel(ProjectConnection conn, String initPath, boolean offline, boolean diagnose, boolean configureOnDemand, List<String> compileTasks, long timeoutMs, File daemonJava) throws IOException {
        Path tmpFacts = Files.createTempFile("langserve-gradle-", ".facts");
        ByteArrayOutputStream errBuf = new ByteArrayOutputStream();
        ByteArrayOutputStream outBuf = new ByteArrayOutputStream();
        List<String> tasks = new ArrayList<>();
        tasks.add("langserveModel");
        if (diagnose) {
            for (String t : compileTasks) {
                if (t != null && !t.isEmpty() && !tasks.contains(t)) tasks.add(t);
            }
        }
        String facts = "";
        String stderr = "";
        boolean timedOut = false;
        boolean ranClean = false;
        try {
            List<String> args = new ArrayList<>();
            args.add("--console=plain");
            args.add("--no-configuration-cache");
            args.add(configureOnDemand ? "--configure-on-demand" : "--no-configure-on-demand");
            args.add("--continue");
            args.add("-I");
            args.add(initPath);
            args.add("-Dlangserve.out=" + tmpFacts.toAbsolutePath().toString());
            if (offline) args.add("--offline");
            String[] taskArr = tasks.toArray(new String[0]);
            timedOut = withTimeout(timeoutMs, tok -> {
                BuildLauncher build = conn.newBuild()
                    .forTasks(taskArr)
                    .withArguments(args)
                    .withCancellationToken(tok)
                    .setStandardOutput(outBuf)
                    .setStandardError(errBuf);
                if (daemonJava != null) build.setJavaHome(daemonJava);
                build.run();
            });
            ranClean = !timedOut;
        } catch (Throwable t) {
            if (t instanceof BuildCancelledException) timedOut = true;
            stderr = errBuf.toString(StandardCharsets.UTF_8);
            if (stderr.isEmpty()) stderr = describe(t);
        } finally {
            try {
                if (Files.exists(tmpFacts)) {
                    facts = Files.readString(tmpFacts, StandardCharsets.UTF_8);
                }
            } catch (Throwable ignored) {}
            try { Files.deleteIfExists(tmpFacts); } catch (Throwable ignored) {}
        }
        if (stderr.isEmpty()) stderr = errBuf.toString(StandardCharsets.UTF_8);
        if (ranClean) {
            return new InitResult(facts, stderr, true, true, false);
        }
        if (!facts.isEmpty()) {
            // Init script already ran and emitted facts (either done\n with javac compile errors,
            // or problem\t lines for a broken script). Do not double-run IdeaProject.
            return new InitResult(facts, stderr, true, false, timedOut);
        }
        return new InitResult(facts, stderr, false, !diagnose, timedOut);
    }

    private static final class IdeaModelAction implements BuildAction<IdeaProject>, Serializable {
        private static final long serialVersionUID = 1L;
        @Override
        public IdeaProject execute(BuildController controller) {
            return controller.getModel(IdeaProject.class);
        }
    }

    private static void extractIdeaFacts(IdeaProject idea, StringBuilder sb) {
        Set<String> jars = new LinkedHashSet<>();
        Set<String> pyWheels = new LinkedHashSet<>();
        Set<String> pySeen = new LinkedHashSet<>();
        for (IdeaModule m : idea.getModules()) {
            String path = m.getGradleProject() != null ? m.getGradleProject().getPath() : ":";
            String name = ":".equals(path) ? m.getName() : path;
            File projDir = m.getGradleProject() != null ? m.getGradleProject().getProjectDirectory() : null;
            for (IdeaContentRoot cr : m.getContentRoots()) {
                for (IdeaSourceDirectory sd : cr.getSourceDirectories()) {
                    File d = sd.getDirectory();
                    if (d != null && d.isDirectory()) {
                        appendFact(sb, "root", name, d.getPath(), sd.isGenerated() ? "generated" : "main");
                    }
                }
                for (IdeaSourceDirectory td : cr.getTestDirectories()) {
                    File d = td.getDirectory();
                    if (d != null && d.isDirectory()) {
                        appendFact(sb, "root", name, d.getPath(), td.isGenerated() ? "generated" : "test");
                    }
                }
            }
            if (projDir != null && projDir.isDirectory()) {
                String[][] pyDirs = { { "src/main/python", "main" }, { "src/test/python", "test" } };
                for (String[] pair : pyDirs) {
                    File d = new File(projDir, pair[0]);
                    if (d.isDirectory() && pySeen.add("root:" + d.getPath())) {
                        appendFact(sb, "lang_root", "python", d.getPath());
                    }
                }
                File[] venvDirs = {
                    new File(projDir, "build/venv"),
                    new File(projDir, "build/.venv"),
                    new File(projDir, "build/python/venv"),
                    new File(projDir, ".gradle/python")
                };
                for (File vd : venvDirs) {
                    if (vd.isDirectory() && pySeen.add("venv:" + vd.getPath())) {
                        appendFact(sb, "py_venv", vd.getPath());
                    }
                }
            }
            for (IdeaDependency dep : m.getDependencies()) {
                if (dep instanceof IdeaSingleEntryLibraryDependency) {
                    File f = ((IdeaSingleEntryLibraryDependency) dep).getFile();
                    if (f != null && f.isFile()) {
                        String fn = f.getName();
                        if (fn.endsWith(".whl") || fn.endsWith(".tar.gz")) {
                            pyWheels.add(f.getPath());
                        } else {
                            jars.add(f.getPath());
                        }
                    }
                }
            }
            appendFact(sb, "module", name, projDir != null ? projDir.getPath() : "", "", "true");
        }
        for (String j : jars) appendFact(sb, "jar", j);
        for (String w : pyWheels) appendFact(sb, "py_wheel", w);
        appendFact(sb, "done");
    }

    private IdeaResult queryPhasedBuildAction(ProjectConnection conn, boolean offline, boolean configureOnDemand, long timeoutMs, File daemonJava) {
        ByteArrayOutputStream errBuf = new ByteArrayOutputStream();
        ByteArrayOutputStream outBuf = new ByteArrayOutputStream();
        StringBuilder sb = new StringBuilder();
        boolean timedOut = false;
        try {
            List<String> args = new ArrayList<>();
            args.add("--console=plain");
            if (configureOnDemand) args.add("--configure-on-demand");
            if (offline) args.add("--offline");
            final IdeaProject[] holder = new IdeaProject[1];
            timedOut = withTimeout(timeoutMs, tok -> {
                BuildActionExecuter<Void> exec = conn.action()
                    .projectsLoaded(new IdeaModelAction(), model -> holder[0] = model)
                    .build()
                    .withArguments(args)
                    .withCancellationToken(tok)
                    .setStandardOutput(outBuf)
                    .setStandardError(errBuf);
                if (daemonJava != null) exec.setJavaHome(daemonJava);
                exec.run();
            });
            IdeaProject idea = holder[0];
            if (idea == null) {
                String err = errBuf.toString(StandardCharsets.UTF_8);
                return new IdeaResult(sb.toString(), err.isEmpty() ? "phased build action returned no model" : err, false, timedOut);
            }
            extractIdeaFacts(idea, sb);
            return new IdeaResult(sb.toString(), errBuf.toString(StandardCharsets.UTF_8), true, false);
        } catch (Throwable t) {
            if (t instanceof BuildCancelledException) timedOut = true;
            String err = errBuf.toString(StandardCharsets.UTF_8);
            if (err.isEmpty()) err = describe(t);
            return new IdeaResult(sb.toString(), err, false, timedOut);
        }
    }

    private static File findDaemonJavaHome(String requested) {
        if (requested != null && !requested.isEmpty()) {
            File f = new File(requested);
            if (f.isDirectory()) return f;
        }
        String env = System.getenv("JAVA_HOME");
        if (env != null && !env.isEmpty() && new File(env, "bin/javac").isFile()) {
            return new File(env);
        }
        String self = System.getProperty("java.home", "");
        if (!self.isEmpty() && new File(self, "bin/javac").isFile()) {
            return new File(self);
        }
        String path = System.getenv("PATH");
        if (path != null) {
            for (String p : path.split(File.pathSeparator)) {
                if (p.isEmpty()) continue;
                File jc = new File(p, "javac");
                if (jc.isFile() && jc.canExecute()) {
                    try {
                        File real = jc.toPath().toRealPath().toFile();
                        File bin = real.getParentFile();
                        if (bin != null && bin.getParentFile() != null) return bin.getParentFile();
                    } catch (IOException ignored) {}
                }
            }
        }
        return null;
    }

    private static final class IdeaResult {
        final String facts;
        final String stderr;
        final boolean ok;
        final boolean timedOut;
        IdeaResult(String facts, String stderr, boolean ok, boolean timedOut) {
            this.facts = facts;
            this.stderr = stderr;
            this.ok = ok;
            this.timedOut = timedOut;
        }
    }

    private IdeaResult queryIdeaModel(ProjectConnection conn, boolean offline, boolean configureOnDemand, long timeoutMs, File daemonJava) {
        ByteArrayOutputStream errBuf = new ByteArrayOutputStream();
        ByteArrayOutputStream outBuf = new ByteArrayOutputStream();
        StringBuilder sb = new StringBuilder();
        boolean timedOut = false;
        try {
            List<String> args = new ArrayList<>();
            args.add("--console=plain");
            if (configureOnDemand) args.add("--configure-on-demand");
            if (offline) args.add("--offline");
            final IdeaProject[] holder = new IdeaProject[1];
            timedOut = withTimeout(timeoutMs, tok -> {
                ModelBuilder<IdeaProject> mb = conn.model(IdeaProject.class)
                    .withArguments(args)
                    .withCancellationToken(tok)
                    .setStandardOutput(outBuf)
                    .setStandardError(errBuf);
                if (daemonJava != null) mb.setJavaHome(daemonJava);
                holder[0] = mb.get();
            });
            IdeaProject idea = holder[0];
            if (idea == null) {
                return new IdeaResult(sb.toString(), "timed out", false, timedOut);
            }
            extractIdeaFacts(idea, sb);
            return new IdeaResult(sb.toString(), errBuf.toString(StandardCharsets.UTF_8), true, false);
        } catch (Throwable t) {
            if (t instanceof BuildCancelledException) timedOut = true;
            String err = errBuf.toString(StandardCharsets.UTF_8);
            if (err.isEmpty()) err = describe(t);
            return new IdeaResult(sb.toString(), err, false, timedOut);
        }
    }

    private Map<String, Object> gradleCompile(Map<String, Object> params) throws IOException {
        String dir = asString(params.get("dir"), "");
        if (dir.isEmpty()) throw new IllegalArgumentException("missing dir");
        boolean offline = asBool(params.get("offline"), true);
        long timeoutMs = asLong(params.get("timeoutMs"), 0L);
        String gradleHome = asString(params.get("gradleHome"), "");
        File daemonJava = findDaemonJavaHome(asString(params.get("javaHome"), ""));
        List<String> tasks = asStringList(params.get("tasks"));
        if (tasks.isEmpty()) tasks = Collections.singletonList("testClasses");

        ProjectConnection conn = connect(dir, gradleHome);
        ByteArrayOutputStream outBuf = new ByteArrayOutputStream();
        ByteArrayOutputStream errBuf = new ByteArrayOutputStream();
        boolean ok = false;
        boolean timedOut = false;
        try {
            List<String> args = new ArrayList<>();
            args.add("--console=plain");
            args.add("--continue");
            if (offline) args.add("--offline");
            String[] taskArr = tasks.toArray(new String[0]);
            timedOut = withTimeout(timeoutMs, tok -> {
                BuildLauncher build = conn.newBuild()
                    .forTasks(taskArr)
                    .withArguments(args)
                    .withCancellationToken(tok)
                    .setStandardOutput(outBuf)
                    .setStandardError(errBuf);
                if (daemonJava != null) build.setJavaHome(daemonJava);
                build.run();
            });
            ok = !timedOut;
        } catch (Throwable t) {
            ok = false;
            if (t instanceof BuildCancelledException) timedOut = true;
            if (errBuf.size() == 0) {
                errBuf.write(describe(t).getBytes(StandardCharsets.UTF_8));
            }
        }
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("ok", Boolean.valueOf(ok));
        res.put("timedOut", Boolean.valueOf(timedOut));
        res.put("stdout", outBuf.toString(StandardCharsets.UTF_8));
        res.put("stderr", errBuf.toString(StandardCharsets.UTF_8));
        return res;
    }

    private static List<String> filterJavacOpts(List<String> raw, boolean allowPlugin) {
        List<String> out = new ArrayList<>();
        for (int i = 0; i < raw.size(); i++) {
            String o = raw.get(i);
            if (o == null || o.isEmpty()) continue;
            if (o.startsWith("-A") || o.equals("--enable-preview") || o.startsWith("-Xlint")
                || (allowPlugin && o.startsWith("-Xplugin:"))) {
                out.add(o);
            } else if ((o.equals("-processor") || o.equals("--release") || o.equals("-source") || o.equals("-target"))
                && i + 1 < raw.size()) {
                out.add(o);
                out.add(raw.get(++i));
            }
        }
        return out;
    }

    private static List<Map<String, Object>> collectDiagnostics(DiagnosticCollector<JavaFileObject> diags) {
        List<Map<String, Object>> out = new ArrayList<>();
        for (Diagnostic<? extends JavaFileObject> d : diags.getDiagnostics()) {
            Map<String, Object> m = new LinkedHashMap<>();
            JavaFileObject src = d.getSource();
            m.put("file", src != null ? src.getName() : "");
            m.put("line", Long.valueOf(d.getLineNumber()));
            m.put("col", Long.valueOf(d.getColumnNumber()));
            m.put("kind", d.getKind() != null ? d.getKind().name().toLowerCase(Locale.ROOT) : "error");
            m.put("code", d.getCode() != null ? d.getCode() : "");
            m.put("message", d.getMessage(Locale.ROOT));
            out.add(m);
        }
        return out;
    }

    private Map<String, Object> javacProcess(Map<String, Object> params) throws IOException {
        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        if (compiler == null) throw new IllegalStateException("no system JavaCompiler (jdk.compiler missing)");
        List<String> files = asStringList(params.get("files"));
        List<String> cp = asStringList(params.get("classpath"));
        List<String> pp = asStringList(params.get("processorPath"));
        List<String> rawOpts = asStringList(params.get("options"));
        String outDir = asString(params.get("outDir"), "");
        if (outDir.isEmpty()) throw new IllegalArgumentException("missing outDir");
        Path outPath = Paths.get(outDir);
        Path clsPath = outPath.resolve(".cls");
        Files.createDirectories(outPath);
        Files.createDirectories(clsPath);

        List<String> opts = new ArrayList<>();
        opts.add("-proc:only");
        opts.add("-s");
        opts.add(outPath.toAbsolutePath().toString());
        opts.add("-d");
        opts.add(clsPath.toAbsolutePath().toString());
        if (!cp.isEmpty()) {
            opts.add("-cp");
            opts.add(String.join(File.pathSeparator, cp));
        }
        if (!pp.isEmpty()) {
            opts.add("-processorpath");
            opts.add(String.join(File.pathSeparator, pp));
        }
        opts.addAll(filterJavacOpts(rawOpts, false));

        DiagnosticCollector<JavaFileObject> diags = new DiagnosticCollector<>();
        StringWriter logBuf = new StringWriter();
        boolean ok = false;
        try (StandardJavaFileManager fm = compiler.getStandardFileManager(diags, Locale.ROOT, StandardCharsets.UTF_8)) {
            Iterable<? extends JavaFileObject> units = fm.getJavaFileObjectsFromStrings(files);
            JavaCompiler.CompilationTask task = compiler.getTask(logBuf, fm, diags, opts, null, units);
            ok = Boolean.TRUE.equals(task.call());
        }
        List<String> generated = new ArrayList<>();
        try (java.util.stream.Stream<Path> walk = Files.walk(outPath)) {
            walk.filter(p -> Files.isRegularFile(p) && p.toString().endsWith(".java"))
                .sorted()
                .forEach(p -> generated.add(p.toAbsolutePath().toString()));
        }
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("ok", Boolean.valueOf(ok));
        res.put("generatedDir", outPath.toAbsolutePath().toString());
        res.put("generatedFiles", generated);
        res.put("diagnostics", collectDiagnostics(diags));
        if (logBuf.getBuffer().length() > 0) res.put("output", logBuf.toString());
        return res;
    }

    private static final class DiscardJavaFileObject extends SimpleJavaFileObject {
        DiscardJavaFileObject(String name) {
            super(URI.create("mem:///" + name.replace('\\', '/').replaceAll("[^A-Za-z0-9._/$\\-]", "_")), Kind.CLASS);
        }
        @Override
        public OutputStream openOutputStream() {
            return OutputStream.nullOutputStream();
        }
    }

    private static final class DiscardFileManager extends ForwardingJavaFileManager<StandardJavaFileManager> {
        DiscardFileManager(StandardJavaFileManager delegate) {
            super(delegate);
        }
        @Override
        public JavaFileObject getJavaFileForOutput(Location location, String className, JavaFileObject.Kind kind, FileObject sibling) {
            if (location == StandardLocation.CLASS_OUTPUT) {
                return new DiscardJavaFileObject(className.replace('.', '/') + kind.extension);
            }
            return new DiscardJavaFileObject(className.replace('.', '/') + ".out");
        }
    }

    private Map<String, Object> javacPlugins(Map<String, Object> params) throws IOException {
        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        if (compiler == null) throw new IllegalStateException("no system JavaCompiler (jdk.compiler missing)");
        List<String> files = asStringList(params.get("files"));
        List<String> cp = asStringList(params.get("classpath"));
        List<String> pp = asStringList(params.get("processorPath"));
        List<String> rawOpts = asStringList(params.get("options"));

        List<String> opts = new ArrayList<>();
        opts.add("-proc:none");
        if (!cp.isEmpty()) {
            opts.add("-cp");
            opts.add(String.join(File.pathSeparator, cp));
        }
        if (!pp.isEmpty()) {
            opts.add("-processorpath");
            opts.add(String.join(File.pathSeparator, pp));
        }
        opts.addAll(filterJavacOpts(rawOpts, true));

        DiagnosticCollector<JavaFileObject> diags = new DiagnosticCollector<>();
        StringWriter logBuf = new StringWriter();
        boolean ok = false;
        try (StandardJavaFileManager baseFm = compiler.getStandardFileManager(diags, Locale.ROOT, StandardCharsets.UTF_8);
             DiscardFileManager fm = new DiscardFileManager(baseFm)) {
            Iterable<? extends JavaFileObject> units = baseFm.getJavaFileObjectsFromStrings(files);
            JavacTask task = (JavacTask) compiler.getTask(logBuf, fm, diags, opts, null, units);
            task.parse();
            task.analyze();
            ok = diags.getDiagnostics().stream().noneMatch(d -> d.getKind() == Diagnostic.Kind.ERROR);
        }
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("ok", Boolean.valueOf(ok));
        res.put("diagnostics", collectDiagnostics(diags));
        if (logBuf.getBuffer().length() > 0) res.put("output", logBuf.toString());
        return res;
    }

    private Map<String, Object> jdiInfo() {
        Map<String, Object> res = new LinkedHashMap<>();
        List<String> names = new ArrayList<>();
        boolean available = false;
        try {
            Class<?> boot = Class.forName("com.sun.jdi.Bootstrap");
            Method vmmMethod = boot.getMethod("virtualMachineManager");
            Object vmm = vmmMethod.invoke(null);
            Class<?> vmmIf = Class.forName("com.sun.jdi.VirtualMachineManager");
            Method allConn = vmmIf.getMethod("allConnectors");
            Class<?> connIf = Class.forName("com.sun.jdi.connect.Connector");
            Method nameM = connIf.getMethod("name");
            Object list = allConn.invoke(vmm);
            if (list instanceof List<?>) {
                for (Object item : (List<?>) list) {
                    Object n = nameM.invoke(item);
                    if (n != null) names.add(String.valueOf(n));
                }
            }
            available = true;
        } catch (Throwable ignored) {
            available = false;
        }
        res.put("available", Boolean.valueOf(available));
        res.put("connectors", names);
        return res;
    }

    private static void appendFact(StringBuilder sb, Object... parts) {
        for (int i = 0; i < parts.length; i++) {
            if (i > 0) sb.append('\t');
            sb.append(String.valueOf(parts[i]).replaceAll("[\\t\\r\\n]+", " "));
        }
        sb.append('\n');
    }

    private void respondOk(Object id, Object result) {
        Map<String, Object> msg = new LinkedHashMap<>();
        msg.put("id", id);
        msg.put("ok", Boolean.TRUE);
        msg.put("result", result);
        rpcOut.println(Json.stringify(msg));
        rpcOut.flush();
    }

    private void respondError(Object id, String error) {
        Map<String, Object> msg = new LinkedHashMap<>();
        msg.put("id", id);
        msg.put("ok", Boolean.FALSE);
        msg.put("error", error == null ? "error" : error);
        rpcOut.println(Json.stringify(msg));
        rpcOut.flush();
    }

    private static String describe(Throwable t) {
        List<String> parts = new ArrayList<>();
        for (Throwable c = t; c != null && parts.size() < 5; c = c.getCause()) {
            String m = c.getMessage();
            if (m != null && !m.isEmpty() && !parts.contains(m)) parts.add(m);
        }
        return parts.isEmpty() ? t.getClass().getSimpleName() : String.join(": ", parts);
    }

    private static String asString(Object o, String dflt) {
        return o == null ? dflt : String.valueOf(o);
    }

    private static boolean asBool(Object o, boolean dflt) {
        if (o instanceof Boolean) return ((Boolean) o).booleanValue();
        return dflt;
    }

    private static long asLong(Object o, long dflt) {
        if (o instanceof Number) return ((Number) o).longValue();
        return dflt;
    }

    private static List<String> asStringList(Object o) {
        List<String> out = new ArrayList<>();
        if (o instanceof List<?>) {
            for (Object item : (List<?>) o) {
                if (item != null) out.add(String.valueOf(item));
            }
        }
        return out;
    }

    /** Minimal RFC-8259 JSON parser and serializer with no external dependencies. */
    static final class Json {
        private final String s;
        private int i;

        private Json(String s) {
            this.s = s;
        }

        static Object parse(String s) {
            Json p = new Json(s);
            p.ws();
            Object v = p.value();
            p.ws();
            if (p.i != p.s.length()) throw new IllegalArgumentException("trailing JSON at " + p.i);
            return v;
        }

        private void ws() {
            while (i < s.length()) {
                char c = s.charAt(i);
                if (c == ' ' || c == '\t' || c == '\r' || c == '\n') i++;
                else break;
            }
        }

        private Object value() {
            ws();
            if (i >= s.length()) throw new IllegalArgumentException("unexpected end of JSON");
            char c = s.charAt(i);
            if (c == '{') return object();
            if (c == '[') return array();
            if (c == '"') return string();
            if (c == 't') { expect("true"); return Boolean.TRUE; }
            if (c == 'f') { expect("false"); return Boolean.FALSE; }
            if (c == 'n') { expect("null"); return null; }
            if (c == '-' || (c >= '0' && c <= '9')) return number();
            throw new IllegalArgumentException("unexpected char '" + c + "' at " + i);
        }

        private void expect(String lit) {
            if (!s.startsWith(lit, i)) throw new IllegalArgumentException("expected " + lit + " at " + i);
            i += lit.length();
        }

        private Map<String, Object> object() {
            Map<String, Object> m = new LinkedHashMap<>();
            i++; // '{'
            ws();
            if (i < s.length() && s.charAt(i) == '}') { i++; return m; }
            while (true) {
                ws();
                if (i >= s.length() || s.charAt(i) != '"') throw new IllegalArgumentException("expected key at " + i);
                String k = string();
                ws();
                if (i >= s.length() || s.charAt(i) != ':') throw new IllegalArgumentException("expected ':' at " + i);
                i++;
                m.put(k, value());
                ws();
                if (i >= s.length()) throw new IllegalArgumentException("unterminated object");
                char c = s.charAt(i++);
                if (c == '}') return m;
                if (c != ',') throw new IllegalArgumentException("expected ',' or '}' at " + (i - 1));
            }
        }

        private List<Object> array() {
            List<Object> a = new ArrayList<>();
            i++; // '['
            ws();
            if (i < s.length() && s.charAt(i) == ']') { i++; return a; }
            while (true) {
                a.add(value());
                ws();
                if (i >= s.length()) throw new IllegalArgumentException("unterminated array");
                char c = s.charAt(i++);
                if (c == ']') return a;
                if (c != ',') throw new IllegalArgumentException("expected ',' or ']' at " + (i - 1));
            }
        }

        private String string() {
            i++; // '"'
            StringBuilder b = new StringBuilder();
            while (i < s.length()) {
                char c = s.charAt(i++);
                if (c == '"') return b.toString();
                if (c == '\\') {
                    if (i >= s.length()) throw new IllegalArgumentException("unterminated escape");
                    char e = s.charAt(i++);
                    switch (e) {
                        case '"': b.append('"'); break;
                        case '\\': b.append('\\'); break;
                        case '/': b.append('/'); break;
                        case 'b': b.append('\b'); break;
                        case 'f': b.append('\f'); break;
                        case 'n': b.append('\n'); break;
                        case 'r': b.append('\r'); break;
                        case 't': b.append('\t'); break;
                        case 'u':
                            if (i + 4 > s.length()) throw new IllegalArgumentException("bad \\u escape");
                            b.append((char) Integer.parseInt(s.substring(i, i + 4), 16));
                            i += 4;
                            break;
                        default:
                            throw new IllegalArgumentException("bad escape \\" + e);
                    }
                } else {
                    b.append(c);
                }
            }
            throw new IllegalArgumentException("unterminated string");
        }

        private Number number() {
            int start = i;
            boolean dbl = false;
            if (s.charAt(i) == '-') i++;
            while (i < s.length() && s.charAt(i) >= '0' && s.charAt(i) <= '9') i++;
            if (i < s.length() && s.charAt(i) == '.') {
                dbl = true;
                i++;
                while (i < s.length() && s.charAt(i) >= '0' && s.charAt(i) <= '9') i++;
            }
            if (i < s.length() && (s.charAt(i) == 'e' || s.charAt(i) == 'E')) {
                dbl = true;
                i++;
                if (i < s.length() && (s.charAt(i) == '+' || s.charAt(i) == '-')) i++;
                while (i < s.length() && s.charAt(i) >= '0' && s.charAt(i) <= '9') i++;
            }
            String num = s.substring(start, i);
            if (dbl) return Double.valueOf(num);
            return Long.valueOf(num);
        }

        static String stringify(Object v) {
            StringBuilder b = new StringBuilder();
            write(b, v);
            return b.toString();
        }

        private static void write(StringBuilder b, Object v) {
            if (v == null) { b.append("null"); return; }
            if (v instanceof Boolean || v instanceof Number) { b.append(v); return; }
            if (v instanceof String) { quote(b, (String) v); return; }
            if (v instanceof Map<?, ?>) {
                b.append('{');
                boolean first = true;
                for (Map.Entry<?, ?> e : ((Map<?, ?>) v).entrySet()) {
                    if (!first) b.append(',');
                    first = false;
                    quote(b, String.valueOf(e.getKey()));
                    b.append(':');
                    write(b, e.getValue());
                }
                b.append('}');
                return;
            }
            if (v instanceof Collection<?>) {
                b.append('[');
                boolean first = true;
                for (Object item : (Collection<?>) v) {
                    if (!first) b.append(',');
                    first = false;
                    write(b, item);
                }
                b.append(']');
                return;
            }
            quote(b, String.valueOf(v));
        }

        private static void quote(StringBuilder b, String s) {
            b.append('"');
            for (int k = 0; k < s.length(); k++) {
                char c = s.charAt(k);
                switch (c) {
                    case '"': b.append("\\\""); break;
                    case '\\': b.append("\\\\"); break;
                    case '\b': b.append("\\b"); break;
                    case '\f': b.append("\\f"); break;
                    case '\n': b.append("\\n"); break;
                    case '\r': b.append("\\r"); break;
                    case '\t': b.append("\\t"); break;
                    default:
                        if (c < 0x20) {
                            b.append(String.format("\\u%04x", (int) c));
                        } else {
                            b.append(c);
                        }
                }
            }
            b.append('"');
        }
    }
}
