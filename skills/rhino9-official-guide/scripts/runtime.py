"""Runs inside Rhino 9 Python 3. REQUEST and RESPONSE are supplied by the driver."""
import json
import math
import traceback
from pathlib import Path
import Rhino
import System


def guid(value):
    return System.Guid(str(value))


def point(values):
    if len(values) != 3 or not all(math.isfinite(float(v)) for v in values):
        raise ValueError('Expected three finite coordinates')
    return Rhino.Geometry.Point3d(*map(float, values))


def rhino_doc(request):
    serial = request.get('document_serial')
    if serial is None:
        raise ValueError('document_serial is required; inspect sessions first')
    doc = Rhino.RhinoDoc.FromRuntimeSerialNumber(int(serial))
    if doc is None:
        raise ValueError('Rhino document no longer exists')
    return doc


def doc_summary(doc):
    return {'document_serial': int(doc.RuntimeSerialNumber), 'name': doc.Name,
            'path': doc.Path, 'units': str(doc.ModelUnitSystem),
            'absolute_tolerance': doc.ModelAbsoluteTolerance,
            'object_count': sum(1 for o in doc.Objects if not o.IsDeleted), 'modified': doc.Modified}


def geometry_summary(obj):
    geo = obj.Geometry
    box = geo.GetBoundingBox(True)
    result = {'id': str(obj.Id), 'type': str(obj.ObjectType), 'name': obj.Attributes.Name,
              'layer_index': obj.Attributes.LayerIndex, 'valid': geo.IsValid,
              'bbox': [[box.Min.X, box.Min.Y, box.Min.Z], [box.Max.X, box.Max.Y, box.Max.Z]]}
    if isinstance(geo, Rhino.Geometry.Curve):
        result['length'] = geo.GetLength()
        ok, circle = geo.TryGetCircle()
        if ok:
            result['radius'] = circle.Radius
    return result


def load_gh():
    import clr
    clr.AddReference('Grasshopper')
    import Grasshopper
    from Grasshopper.Plugin import GH_RhinoScriptInterface
    GH_RhinoScriptInterface().LoadEditor()
    return Grasshopper


def gh_doc(request):
    gh = load_gh()
    target = str(request.get('gh_document_id', ''))
    for doc in gh.Instances.DocumentServer:
        if str(doc.DocumentID) == target:
            return doc
    raise ValueError('Grasshopper document not found; use gh_documents or gh_open')


def gh_object(doc, instance_id):
    obj = doc.FindObject(guid(instance_id), False)
    if obj is None:
        raise ValueError('Grasshopper instance GUID not found')
    return obj


def ports(obj, output=False):
    if hasattr(obj, 'Params'):
        return list(obj.Params.Output if output else obj.Params.Input)
    if hasattr(obj, 'VolatileData'):
        return [obj]
    return []


def diagnostics(doc):
    from Grasshopper.Kernel import GH_RuntimeMessageLevel
    result = []
    for obj in doc.Objects:
        if not hasattr(obj, 'RuntimeMessages'):
            continue
        for level in (GH_RuntimeMessageLevel.Error, GH_RuntimeMessageLevel.Warning):
            for message in obj.RuntimeMessages(level):
                result.append({'instance_id': str(obj.InstanceGuid), 'level': str(level), 'message': str(message)})
    return result


def gh_graph(doc):
    result = []
    for obj in doc.Objects:
        record = {'instance_id': str(obj.InstanceGuid), 'type_id': str(obj.ComponentGuid),
                  'name': obj.Name, 'nickname': obj.NickName, 'inputs': [], 'outputs': []}
        for output, key in ((False, 'inputs'), (True, 'outputs')):
            for index, param in enumerate(ports(obj, output)):
                record[key].append({'index': index, 'name': param.Name, 'nickname': param.NickName,
                                    'sources': [str(s.InstanceGuid) for s in param.Sources]})
        if hasattr(obj, 'Slider'):
            record['value'] = System.Convert.ToDouble(obj.CurrentValue)
            record['minimum'] = System.Convert.ToDouble(obj.Slider.Minimum)
            record['maximum'] = System.Convert.ToDouble(obj.Slider.Maximum)
        result.append(record)
    return {'gh_document_id': str(doc.DocumentID), 'path': doc.FilePath,
            'objects': result, 'diagnostics': diagnostics(doc)}


def solve(doc):
    if int(doc.SolutionDepth) != 0:
        raise RuntimeError('GH is solving; retry after completion, no recursive NewSolution')
    from Grasshopper.Kernel import GH_Document
    if not GH_Document.EnableSolutions:
        raise RuntimeError('Grasshopper solver is globally disabled; enable explicitly before solving')
    doc.NewSolution(False)
    messages = diagnostics(doc)
    return {'solution_state': str(doc.SolutionState), 'diagnostics': messages,
            'has_errors': any(m['level'] == 'Error' for m in messages)}


def gh_save(doc, path):
    from Grasshopper.Kernel import GH_DocumentIO
    target = Path(path).expanduser()
    if not target.is_absolute() or target.suffix.lower() not in ('.gh', '.ghx'):
        raise ValueError('Expected absolute .gh or .ghx output path')
    if target.exists():
        raise ValueError('Output exists; choose a new path instead of overwriting')
    target.parent.mkdir(parents=True, exist_ok=True)
    io = GH_DocumentIO()
    io.Document = doc
    if not io.SaveQuiet(str(target)) or not target.is_file() or not target.stat().st_size:
        raise RuntimeError('GH save failed')
    return {'path': str(target), 'bytes': target.stat().st_size}


def execute(request):
    if Rhino.RhinoApp.Version.Major != 9:
        raise RuntimeError('Rhino 9 is required for this adapter')
    action = request['action']
    if action == 'documents':
        return {'version': str(Rhino.RhinoApp.Version),
                'documents': [doc_summary(d) for d in Rhino.RhinoDoc.OpenDocuments()]}
    if action == 'inspect':
        doc = rhino_doc(request)
        limit = min(max(int(request.get('limit', 100)), 1), 500)
        objs = [o for o in doc.Objects if not o.IsDeleted]
        wanted = request.get('object_ids')
        if wanted is not None:
            wanted = set(map(str, wanted))
            objs = [o for o in objs if str(o.Id) in wanted]
        return {**doc_summary(doc), 'objects': [geometry_summary(o) for o in objs[:limit]],
                'matched': len(objs), 'truncated': len(objs) > limit,
                'layers': [{'index': l.Index, 'name': l.FullPath, 'id': str(l.Id)} for l in doc.Layers if not l.IsDeleted]}
    if action == 'macro':
        doc = rhino_doc(request)
        active = Rhino.RhinoDoc.ActiveDoc
        if active is None or active.RuntimeSerialNumber != doc.RuntimeSerialNumber:
            raise ValueError('Macros act on the UI active document; target must match it')
        macro = request['macro']
        if not isinstance(macro, str) or not macro.strip():
            raise ValueError('Expected a complete Rhino command macro')
        before = {str(o.Id) for o in doc.Objects if not o.IsDeleted}
        succeeded = Rhino.RhinoApp.RunScript(macro, False)
        created = [geometry_summary(o) for o in doc.Objects if not o.IsDeleted and str(o.Id) not in before]
        return {'command_returned_success': bool(succeeded), 'created_ids': [o['id'] for o in created],
                'created_objects': created, 'verification_required': True}
    if action == 'create_circle':
        doc = rhino_doc(request)
        radius = float(request['radius'])
        if not math.isfinite(radius) or radius <= 0:
            raise ValueError('Radius must be positive and finite')
        circle = Rhino.Geometry.Circle(point(request.get('center', [0, 0, 0])), radius)
        record = doc.BeginUndoRecord('Rhino Control: create circle')
        try:
            attrs = Rhino.DocObjects.ObjectAttributes()
            attrs.Name = request.get('name', 'RhinoControlCircle')
            attrs.SetUserString('rhino-control-request', request['request_id'])
            object_id = doc.Objects.AddCircle(circle, attrs)
            if object_id == System.Guid.Empty:
                raise RuntimeError('AddCircle failed')
            doc.Views.Redraw()
            return {'created_ids': [str(object_id)], 'object': geometry_summary(doc.Objects.FindId(object_id))}
        finally:
            doc.EndUndoRecord(record)
    if action == 'save_copy':
        doc = rhino_doc(request)
        path = Path(request['path']).expanduser()
        if not path.is_absolute() or path.suffix.lower() != '.3dm' or path.exists():
            raise ValueError('Use a new absolute .3dm path; overwrite is disabled')
        path.parent.mkdir(parents=True, exist_ok=True)
        before = (doc.Name, doc.Path, doc.Modified)
        options = Rhino.FileIO.FileWriteOptions()
        options.UpdateDocumentPath = False
        options.SuppressDialogBoxes = True
        options.SuppressAllInput = True
        options.WriteSelectedObjectsOnly = False
        options.WriteGeometryOnly = False
        options.WriteUserData = True
        if not doc.Write3dmFile(str(path), options):
            raise RuntimeError('Native 3dm copy failed')
        check = Rhino.FileIO.File3dm.Read(str(path))
        expected = sum(1 for o in doc.Objects if not o.IsDeleted)
        if check is None or check.Objects.Count != expected:
            raise RuntimeError('Native 3dm read-back object count mismatch')
        after = (doc.Name, doc.Path, doc.Modified)
        return {'path': str(path), 'objects': check.Objects.Count,
                'bytes': path.stat().st_size, 'document_state_preserved': before == after}
    if action == 'python':
        import scriptcontext as sc
        doc = rhino_doc(request)
        previous = sc.doc
        record = doc.BeginUndoRecord('Rhino Control: Python task')
        context = {'Rhino': Rhino, 'doc': doc, 'request': request, 'result': None}
        try:
            sc.doc = doc
            exec(compile(request['code'], '<authorized-rhino-task>', 'exec'), context, context)
            return {'result': context.get('result')}
        finally:
            sc.doc = previous
            doc.EndUndoRecord(record)
    if action == 'gh_documents':
        gh = load_gh()
        return {'documents': [{'gh_document_id': str(d.DocumentID), 'path': d.FilePath,
                              'objects': d.ObjectCount} for d in gh.Instances.DocumentServer]}
    if action == 'gh_search':
        gh = load_gh()
        query = request['query'].lower()
        result = []
        for proxy in gh.Instances.ComponentServer.ObjectProxies:
            if query in proxy.Desc.Name.lower():
                result.append({'type_id': str(proxy.Guid), 'name': proxy.Desc.Name,
                               'category': proxy.Desc.Category, 'subcategory': proxy.Desc.SubCategory})
        return {'components': result[:100], 'matched': len(result)}
    if action == 'gh_open':
        gh = load_gh()
        from Grasshopper.Kernel import GH_DocumentIO
        path = Path(request['path']).expanduser()
        if not path.is_absolute() or not path.is_file() or path.suffix.lower() not in ('.gh', '.ghx'):
            raise ValueError('Expected existing absolute .gh or .ghx path')
        for existing in gh.Instances.DocumentServer:
            if existing.FilePath and Path(existing.FilePath).resolve() == path.resolve():
                return {**gh_graph(existing), 'enabled': bool(existing.Enabled), 'reused': True}
        io = GH_DocumentIO()
        if not io.Open(str(path)):
            raise RuntimeError('Cannot read GH definition')
        doc = io.Document
        if any(str(existing.DocumentID) == str(doc.DocumentID) for existing in gh.Instances.DocumentServer):
            raise ValueError('Definition ID already loaded from another path; use the existing document explicitly')
        doc.Enabled = False  # Opening does not explicitly solve unreviewed definitions.
        gh.Instances.DocumentServer.AddDocument(doc)
        return {**gh_graph(doc), 'enabled': False, 'note': 'Use gh_solve with enable_document=true to solve explicitly'}
    if action == 'gh_create':
        gh = load_gh()
        from Grasshopper.Kernel import GH_Document
        doc = GH_Document()
        gh.Instances.DocumentServer.AddDocument(doc)
        return gh_graph(doc)
    if action.startswith('gh_'):
        doc = gh_doc(request)
        if action == 'gh_inspect':
            return gh_graph(doc)
        if action == 'gh_add_slider':
            from Grasshopper.Kernel.Special import GH_NumberSlider
            from System import Decimal
            from System.Drawing import PointF
            lo, hi, value = (float(request[k]) for k in ('minimum', 'maximum', 'value'))
            if not all(math.isfinite(v) for v in (lo, hi, value)) or not lo <= value <= hi or lo >= hi:
                raise ValueError('Invalid slider range/value')
            obj = GH_NumberSlider()
            obj.CreateAttributes()
            obj.Attributes.Pivot = PointF(float(request.get('x', 80)), float(request.get('y', 100)))
            obj.Slider.Minimum = Decimal(lo)
            obj.Slider.Maximum = Decimal(hi)
            obj.SetSliderValue(Decimal(value))
            doc.UndoUtil.RecordAddObjectEvent('Rhino Control: add object', obj)
            doc.AddObject(obj, False)
            doc.Modified()
            return {'instance_id': str(obj.InstanceGuid), 'value': System.Convert.ToDouble(obj.CurrentValue)}
        if action == 'gh_add_component':
            gh = load_gh()
            from System.Drawing import PointF
            obj = gh.Instances.ComponentServer.EmitObject(guid(request['type_id']))
            if obj is None:
                raise ValueError('Unknown component type GUID')
            obj.CreateAttributes()
            obj.Attributes.Pivot = PointF(float(request.get('x', 350)), float(request.get('y', 100)))
            doc.UndoUtil.RecordAddObjectEvent('Rhino Control: add object', obj)
            doc.AddObject(obj, False)
            doc.Modified()
            return {'instance_id': str(obj.InstanceGuid), 'graph': gh_graph(doc)}
        if action == 'gh_connect':
            source = gh_object(doc, request['from_id'])
            target = gh_object(doc, request['to_id'])
            outputs, inputs = ports(source, True), ports(target, False)
            oi, ii = int(request['from_port']), int(request['to_port'])
            if oi < 0 or ii < 0 or oi >= len(outputs) or ii >= len(inputs):
                raise ValueError('Port index outside actual port range')
            doc.UndoUtil.RecordWireEvent('Rhino Control: connect', inputs[ii])
            inputs[ii].AddSource(outputs[oi])
            doc.Modified()
            target.ExpireSolution(False)
            return gh_graph(doc)
        if action == 'gh_set_slider':
            from System import Decimal
            obj = gh_object(doc, request['instance_id'])
            if not hasattr(obj, 'Slider'):
                raise ValueError('Target is not a number slider')
            value = float(request['value'])
            if not math.isfinite(value) or not System.Convert.ToDouble(obj.Slider.Minimum) <= value <= System.Convert.ToDouble(obj.Slider.Maximum):
                raise ValueError('Slider value outside configured range')
            doc.UndoUtil.RecordGenericObjectEvent('Rhino Control: set slider', obj)
            obj.SetSliderValue(Decimal(value))
            doc.Modified()
            obj.ExpireSolution(False)
            return {'instance_id': str(obj.InstanceGuid), 'value': System.Convert.ToDouble(obj.CurrentValue)}
        if action == 'gh_solve':
            if request.get('enable_document'):
                doc.Enabled = True
            if not doc.Enabled:
                raise ValueError('Document is disabled; enable_document=true is required')
            return solve(doc)
        if action == 'gh_output':
            obj = gh_object(doc, request['instance_id'])
            output = ports(obj, True)
            index = int(request.get('port', 0))
            if index < 0 or index >= len(output):
                raise ValueError('Output port index out of range')
            data = output[index].VolatileData
            branches = []
            count = 0
            limit = min(max(int(request.get('limit', 100)), 1), 500)
            for path in data.Paths:
                branch = data.get_Branch(path)
                values = []
                for item in branch:
                    if count >= limit:
                        break
                    values.append(str(item) if item is not None else None)
                    count += 1
                branches.append({'path': str(path), 'values': values})
                if count >= limit:
                    break
            return {'branches': branches, 'data_count': data.DataCount, 'truncated': data.DataCount > count}
        if action == 'gh_save':
            return gh_save(doc, request['path'])
        if action == 'gh_bake':
            target_doc = rhino_doc(request)
            obj = gh_object(doc, request['instance_id'])
            messages = diagnostics(doc)
            if any(m['level'] == 'Error' for m in messages):
                raise RuntimeError('Resolve GH errors before baking')
            from Grasshopper.Kernel import GH_SolutionPhase
            if obj.Phase != GH_SolutionPhase.Computed:
                raise ValueError('Target has no current computed output; solve before baking')
            if not obj.IsBakeCapable:
                raise ValueError('Object is not bake-capable')
            layer_name = request['layer']
            if not layer_name or '::' in layer_name:
                raise ValueError('Provide a nonempty top-level target layer')
            layer_index = target_doc.Layers.FindByFullPath(layer_name, -1)
            record = target_doc.BeginUndoRecord('Rhino Control: bake GH')
            try:
                if layer_index < 0:
                    layer = Rhino.DocObjects.Layer()
                    layer.Name = layer_name
                    layer_index = target_doc.Layers.Add(layer)
                attrs = Rhino.DocObjects.ObjectAttributes()
                attrs.LayerIndex = layer_index
                attrs.SetUserString('rhino-control-request', request['request_id'])
                attrs.SetUserString('grasshopper-source', str(obj.InstanceGuid))
                from System.Collections.Generic import List
                ids = List[System.Guid]()
                obj.BakeGeometry(target_doc, attrs, ids)
                target_doc.Views.Redraw()
                return {'created_ids': [str(i) for i in ids], 'layer': layer_name}
            finally:
                target_doc.EndUndoRecord(record)
        raise ValueError('Unsupported GH action: '+action)
    raise ValueError('Unsupported action: '+action)


def run_request(request_path, response_path):
    request = json.loads(Path(request_path).read_text())
    result = {'request_id': request['request_id'], 'action': request['action']}
    before_rhino = set()
    before_gh = set()
    target_rhino = target_gh = None
    if request.get('document_serial') is not None:
        target_rhino = Rhino.RhinoDoc.FromRuntimeSerialNumber(int(request['document_serial']))
        if target_rhino is not None:
            before_rhino = {str(o.Id) for o in target_rhino.Objects if not o.IsDeleted}
    if request.get('gh_document_id'):
        try:
            target_gh = gh_doc(request)
            before_gh = {str(o.InstanceGuid) for o in target_gh.Objects}
        except Exception:
            pass
    try:
        result.update({'status': 'completed', 'data': execute(request)})
    except Exception as exc:
        result.update({'status': 'failed', 'error': type(exc).__name__, 'message': str(exc),
                       'traceback': traceback.format_exc(), 'partial_changes_possible': True})
        if target_rhino is not None:
            result['new_rhino_ids'] = sorted({str(o.Id) for o in target_rhino.Objects if not o.IsDeleted} - before_rhino)
        if target_gh is not None:
            result['new_gh_ids'] = sorted({str(o.InstanceGuid) for o in target_gh.Objects} - before_gh)
    target = Path(response_path)
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
    temporary.replace(target)
