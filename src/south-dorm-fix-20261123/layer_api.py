import Rhino,json
result={'serial':doc.RuntimeSerialNumber,'path':doc.Path,'modified':doc.Modified,'properties':[s for s in dir(doc.Layers[3])if not s.startswith('_')]}
