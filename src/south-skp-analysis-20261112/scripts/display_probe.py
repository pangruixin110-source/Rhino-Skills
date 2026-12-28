import Rhino
x=Rhino.Display.DisplayModeDescription.FindByName('Shaded').DisplayAttributes
result={'properties':[n for n in dir(x) if 'Mesh' in n or 'Edge' in n or 'Wire' in n]}
for n in ['MeshSpecificAttributes','MeshWires']:
 if hasattr(x,n):result[n]=[q for q in dir(getattr(x,n)) if not q.startswith('_')]
