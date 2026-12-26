import java.nio.file.*; import java.util.*; import javax.tools.*;
// Judge WS: one directory a test; prints dir/file<TAB>line<TAB>endline<TAB>code<TAB>mode(must|may)
public class Judge {
  public static void main(String[] a) throws Exception {
    Path ws=Path.of(a[0]).toAbsolutePath(); JavaCompiler c=ToolProvider.getSystemJavaCompiler();
    List<Path> dirs; try(var s=Files.list(ws)){dirs=s.filter(Files::isDirectory).sorted().toList();}
    Path out=Files.createTempDirectory(Path.of(a[1]),"cls");
    for(Path d:dirs){ if(a.length>2 && d.getFileName().toString().compareTo(a[2])<0) continue;
      List<Path> fs; try(var s=Files.walk(d)){fs=s.filter(p->p.toString().endsWith(".java")).sorted().toList();}
      for(int mode=0;mode<2;mode++){
        List<String> opt=new ArrayList<>(List.of("-proc:none","-nowarn","-implicit:none","-Xmaxerrs","10000","-d",out.toString(),"-cp",out.toString()));
        opt.add("-XDshould-stop.ifError="+(mode==0?"INIT":"FLOW")); if(mode==0) opt.remove(opt.size()-1);
        DiagnosticCollector<JavaFileObject> dc=new DiagnosticCollector<>(); int m=mode;
        try(var fm=c.getStandardFileManager(dc,null,null)){
          c.getTask(new java.io.StringWriter(),fm,dc,opt,null,fm.getJavaFileObjectsFromPaths(fs)).call();
        }catch(Throwable t){System.out.println(ws.relativize(d)+"\t0\t0\tcrash\t"+(m==0?"must":"may"));}
        boolean any=false;
        for(var x:dc.getDiagnostics()) if(x.getKind()==Diagnostic.Kind.ERROR){ any=true;
          String f=x.getSource()==null?ws.relativize(d).toString():ws.relativize(Path.of(x.getSource().toUri())).toString();
          long l=x.getLineNumber(), e=l; try{ if(x.getSource()!=null&&x.getEndPosition()>x.getPosition()){ String src=x.getSource().getCharContent(true).toString(); for(long i=Math.max(0,x.getPosition());i<x.getEndPosition()&&i<src.length();i++) if(src.charAt((int)i)=='\n') e++; } }catch(Exception q){}
          System.out.println(f+"\t"+l+"\t"+e+"\t"+x.getCode().replace("compiler.err.","")+"\t"+(m==0?"must":"may")+"\t"+x.getMessage(Locale.ROOT).split("\n")[0]);
        }
        if(!any) break;
      }
      try(var s=Files.walk(out)){for(Path p:s.sorted(Comparator.reverseOrder()).toList()) if(!p.equals(out)) Files.delete(p);}
    }
  }
}
