import java.nio.file.*;
import java.util.*;
import javax.tools.*;

/** Every error of javac, as tab-separated lines: java Check.java RELEASE CLASSPATH < list-of-sources. */
public class Check {
    public static void main(String[] a) throws Exception {
        var javac = ToolProvider.getSystemJavaCompiler();
        var files = javac.getStandardFileManager(null, null, null);
        var paths = new ArrayList<Path>();
        for (var in = new Scanner(System.in); in.hasNextLine(); ) paths.add(Path.of(in.nextLine()));
        var options = new ArrayList<>(List.of("-proc:none", "-implicit:none", "-Xmaxerrs", "1000000", "-nowarn", "--release", a[0],
            // Keep going into attribution and flow analysis after errors.
            "-XDshould-stop.ifError=FLOW", "-d", Files.createTempDirectory("parity").toString()));
        boolean modular = paths.stream().anyMatch(p -> p.getFileName().toString().equals("module-info.java"));
        if (a.length > 1 && !a[1].isEmpty()) options.addAll(List.of(modular ? "-p" : "-cp", a[1]));
        DiagnosticListener<JavaFileObject> say = d -> {
            if (d.getKind() != Diagnostic.Kind.ERROR) return;
            var f = d.getSource() == null ? "" : d.getSource().toUri().getPath();
            System.out.println(f + "\t" + d.getLineNumber() + "\t" + d.getCode().replace("compiler.err.", "") + ": " + d.getMessage(Locale.ROOT).replaceAll("\\s+", " "));
        };
        // Errors only: no class files.
        ((com.sun.source.util.JavacTask) javac.getTask(null, files, say, options, null, files.getJavaFileObjectsFromPaths(paths))).analyze();
    }
}
