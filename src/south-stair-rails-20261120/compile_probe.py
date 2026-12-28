import Rhino,System,clr,json
clr.AddReference('Grasshopper');import Grasshopper as GH
server=GH.Instances.ComponentServer
methods=[str(m)for m in server.GetType().GetMethods()if any(s in m.Name for s in ['Load','Proxy','Library','Assembly'])]
assemblies=[{'name':a.GetName().Name,'path':a.Location if not a.IsDynamic else ''}for a in System.AppDomain.CurrentDomain.GetAssemblies()if any(s in a.GetName().Name for s in ['CodeAnalysis','Drawing','Grasshopper','GH_IO'])]
result={'methods':methods,'assemblies':assemblies};json.dump(result,open('.//artifacts/south-stair-rails-20261120/compile-api.json','w'),indent=2)
