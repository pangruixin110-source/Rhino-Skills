import Rhino,System,json
R='.//artifacts/south-stair-rails-20261120/'
j=json.load(open(R+'build-report.json'));ids={r['id']for r in j['added']};s=Rhino.DocObjects.ObjectEnumeratorSettings();s.NormalObjects=True;s.HiddenObjects=True;s.LockedObjects=True;removed=[]
for o in list(doc.Objects.GetObjectList(s)):
 if o.Attributes.GetUserString('PreviewRevision')=='junction-fixed2'and str(o.Id)not in ids:
  doc.Objects.Show(o.Id,True);assert doc.Objects.Delete(o.Id,True);removed.append(str(o.Id))
result={'removed_only_preview_duplicates':removed}
