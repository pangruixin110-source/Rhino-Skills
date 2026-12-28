using System.Collections.Generic; using Rhino.Geometry;
namespace south.FinalStairs.Core { public static partial class StairGeometry {
 public static List<List<Point3d>> CadSlabFaces(StairOptions o, StairLayout l) { return SlabFaces(o,l,l.Steps,o.AbsoluteTolerance); }
 public static Brep CadPrism(List<Point3d> p,double z0,double z1,double tol){return Prism(p,z0,z1,tol);}
 public static Brep CadOpenShell(List<List<Point3d>> p,double tol){return JoinPlanarFaces(p,tol,false);}
 public static Brep CadClosedShell(List<List<Point3d>> p,double tol){return JoinPlanarFaces(p,tol);}
}}
