import System,clr,json
clr.AddReference('Grasshopper');import Grasshopper as GH
B=System.Reflection.BindingFlags
sv=GH.Instances.ComponentServer;t=sv.GetType();r={'nonpublic':[str(m)for m in t.GetMethods(B.NonPublic|B.Instance|B.Static)if any(s in m.Name for s in ['Load','Proxy','Assembly'])],'proxy_types':[{'name':x.FullName,'constructors':[str(c)for c in x.GetConstructors(B.Public|B.NonPublic|B.Instance)]}for x in t.Assembly.GetTypes()if 'Proxy'in x.Name]};json.dump(r,open('.//artifacts/south-stair-rails-20261120/proxy-api.json','w'),indent=2);result=r
