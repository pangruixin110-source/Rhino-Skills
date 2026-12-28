from pathlib import Path
import hashlib,json
W=Path(__file__).resolve().parent;S=W.parent/'south-landscape-stairs-20261126/stairsgen-source/src/StairsPlugin/Core';D=W/'source';D.mkdir(exist_ok=True);manifest=[]
for p in S.glob('*.cs'):
 s=p.read_text();original=s;s=s.replace('namespace Stairs.Core','namespace south.FinalStairs.Core')
 if p.name=='StairGeometry.cs':
  old='''            var result = new StairResult();
            var layout = StairLayout.Compute(o);''';new='''            return BuildFromLayout(o, StairLayout.Compute(o));
        }
        // Project adapter: original engine, with exact CAD section stations supplied by the caller.
        public static StairResult BuildFromLayout(StairOptions o, StairLayout layout)
        {
            var result = new StairResult();''';assert old in s;s=s.replace(old,new,1);s=s.replace('public static class StairGeometry','public static partial class StairGeometry',1)
  s=s.replace('internal static Brep JoinPlanarFaces(List<List<Point3d>> polygons, double tol)','internal static Brep JoinPlanarFaces(List<List<Point3d>> polygons, double tol, bool requireClosed = true)')
  s=s.replace('|| !joined[0].IsSolid || !joined[0].IsValid','|| (requireClosed && !joined[0].IsSolid) || !joined[0].IsValid')
  s=s.replace('brep.MergeCoplanarFaces(tol);','if (requireClosed) brep.MergeCoplanarFaces(tol);')
  s=s.replace('return brep.IsValid && brep.IsSolid ? brep : null;','return brep.IsValid && (!requireClosed || brep.IsSolid) ? brep : null;')
 if p.name=='StairLayout.cs':
  anchor='''        public Point3d SidePoint(double t, double offset, double z)
        {''';assert anchor in s;s=s.replace(anchor,'''        public Func<double,double,double,Point3d> ExactSidePoint;
        public Point3d SidePoint(double t, double offset, double z)
        {
            if (ExactSidePoint != null) return ExactSidePoint(t, offset, z);''',1)
 (D/p.name).write_text(s);manifest.append({'file':p.name,'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'adapted_sha256':hashlib.sha256(s.encode()).hexdigest()})
bridge='''using System.Collections.Generic; using Rhino.Geometry;
namespace south.FinalStairs.Core { public static partial class StairGeometry {
 public static List<List<Point3d>> CadSlabFaces(StairOptions o, StairLayout l) { return SlabFaces(o,l,l.Steps,o.AbsoluteTolerance); }
 public static Brep CadPrism(List<Point3d> p,double z0,double z1,double tol){return Prism(p,z0,z1,tol);}
 public static Brep CadOpenShell(List<List<Point3d>> p,double tol){return JoinPlanarFaces(p,tol,false);}
 public static Brep CadClosedShell(List<List<Point3d>> p,double tol){return JoinPlanarFaces(p,tol);}
}}
''';(D/'CadAdapter.cs').write_text(bridge);(W/'source-manifest.json').write_text(json.dumps({'upstream':'https://github.com/char-papadopoulos/stairsgen-plugin','source_version':'1.4.0 snapshot already used in this project','changes':['isolated namespace','BuildFromLayout public CAD entry','optional exact CAD section mapping in SidePoint','public wrappers reusing SlabFaces, Prism, JoinPlanarFaces'],'files':manifest},indent=2));print('Prepared original 4 core files + thin adapter')
