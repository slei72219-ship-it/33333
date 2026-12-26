"""SAIE offline CLI driver. Set the VFF model start camera to the first saved scene.
No edits to the installed SAIE package. All geometry is emitted by SAIE file build."""
import json,sys
from su_mcp_bridge.core import file_mode
from su_mcp_bridge.cli.sb import main
def use_first_page(builder,cam):
    def inches(vec):return tuple(v/25.4 for v in vec)
    builder.set_camera(eye=inches(cam['eye']),target=inches(cam['target']),up=tuple(cam['up']),perspective=True,fov=cam['fov'])
    return builder
if __name__=='__main__':
    doc=json.load(open(sys.argv[3]))
    assert doc['units']=='mm' and doc['format']=='vff'
    original=file_mode.create_builder_with_units
    def new_builder(*args,**kw):return use_first_page(original(*args,**kw),doc['scenes'][0])
    file_mode.create_builder_with_units=new_builder
    sys.exit(main())
