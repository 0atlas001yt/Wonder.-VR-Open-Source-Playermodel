import bpy

MATERIAL_NAME = "Hazmat_Suit"
TINT_NAME = "Suit_Tint"


def find_socket(sockets, *ids):
    for wanted in ids:
        for socket in sockets:
            if socket.identifier == wanted:
                return socket
    return None


def get_tree_and_bsdf():
    material = bpy.data.materials.get(MATERIAL_NAME)

    if material is None or material.node_tree is None:
        return None, None

    tree = material.node_tree
    bsdf = None

    for node in tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
            break

    return tree, bsdf


class SUIT_OT_add_tint(bpy.types.Operator):
    bl_idname = "suit.add_tint"
    bl_label = "Add Color Tint"

    def execute(self, context):
        tree, bsdf = get_tree_and_bsdf()

        if bsdf is None:
            self.report({'WARNING'}, "Material not found")
            return {'CANCELLED'}

        if tree.nodes.get(TINT_NAME):
            return {'FINISHED'}

        base_color = bsdf.inputs["Base Color"]
        source = None

        if base_color.is_linked:
            source = base_color.links[0].from_socket

        try:
            mix = tree.nodes.new("ShaderNodeMix")
            mix.data_type = 'RGBA'
        except Exception:
            mix = tree.nodes.new("ShaderNodeMixRGB")

        mix.blend_type = 'MULTIPLY'
        mix.name = TINT_NAME
        mix.label = TINT_NAME
        mix.location = (bsdf.location.x - 220, bsdf.location.y)

        strength = find_socket(mix.inputs, "Factor_Float", "Fac")
        color_a = find_socket(mix.inputs, "A_Color", "Color1")
        color_b = find_socket(mix.inputs, "B_Color", "Color2")
        result = find_socket(mix.outputs, "Result_Color", "Color")

        strength.default_value = 1.0
        color_b.default_value = (1.0, 1.0, 1.0, 1.0)

        if source is not None:
            tree.links.new(source, color_a)
        else:
            color_a.default_value = base_color.default_value

        tree.links.new(result, base_color)

        return {'FINISHED'}


class SUIT_OT_remove_tint(bpy.types.Operator):
    bl_idname = "suit.remove_tint"
    bl_label = "Remove Tint"

    def execute(self, context):
        tree, bsdf = get_tree_and_bsdf()

        if tree is None or bsdf is None:
            return {'CANCELLED'}

        mix = tree.nodes.get(TINT_NAME)

        if mix is None:
            return {'CANCELLED'}

        base_color = bsdf.inputs["Base Color"]
        color_a = find_socket(mix.inputs, "A_Color", "Color1")

        if color_a.is_linked:
            tree.links.new(color_a.links[0].from_socket, base_color)
        else:
            base_color.default_value = color_a.default_value

        tree.nodes.remove(mix)

        return {'FINISHED'}


class SUIT_PT_colors(bpy.types.Panel):
    bl_label = "Suit Colors"
    bl_idname = "SUIT_PT_colors"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Suit"

    def draw(self, context):
        tree, bsdf = get_tree_and_bsdf()

        if bsdf is None:
            self.layout.label(text="Material not found")
            return

        box = self.layout.box()
        row = box.row()
        row.label(text="      ")
        column = row.column(align=True)

        mix = tree.nodes.get(TINT_NAME)

        if mix is None:
            column.operator("suit.add_tint", icon='ADD')
            return

        color_b = find_socket(mix.inputs, "B_Color", "Color2")
        strength = find_socket(mix.inputs, "Factor_Float", "Fac")

        column.prop(color_b, "default_value", text="")
        column.prop(strength, "default_value", text="Strength")
        column.separator()
        column.operator("suit.remove_tint", icon='X')


classes = (
    SUIT_OT_add_tint,
    SUIT_OT_remove_tint,
    SUIT_PT_colors,
)


def register():
    for cls in classes:
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass

        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


register()