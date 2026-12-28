import Rhino,System
f=Rhino.FileIO.File3dm();result={'idef':[str(m)for m in f.InstanceDefinitions.GetType().GetMethods()if m.Name in['Add','FindId']],'objects':[str(m)for m in f.Objects.GetType().GetMethods()if m.Name in['AddInstanceObject','AddInstanceDefinition','Add']],'serial':doc.RuntimeSerialNumber,'path':doc.Path,'modified':doc.Modified}
