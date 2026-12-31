import json, os, struct, uuid, zlib, zipfile

ART = [
    "................", ".........XXXX...", "........X....X..", "..............X.",
    "..........X...X.", ".........XXX..X.", "..........XXX...", ".........SXX....",
    "........S.......", ".......S........", "......S.........", ".....S..........",
    "....S...........", "...S............", "..S.............", "................"]

def png(color):
    pal = {".": (0, 0, 0, 0), "X": color, "S": (200, 200, 200, 255)}
    raw = b"".join(b"\0" + b"".join(bytes(pal[c]) for c in row) for row in ART)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

items = {"iron": ((150, 150, 160, 255), "Eisen-Greifhaken"),
         "diamond": ((60, 220, 210, 255), "Diamant-Greifhaken")}

os.makedirs("packs", exist_ok=True)
java = zipfile.ZipFile("packs/greifhaken-java.zip", "w")
bedrock = zipfile.ZipFile("packs/greifhaken-bedrock.mcpack", "w")

java.writestr("pack.mcmeta", json.dumps(
    {"pack": {"description": "Greifhaken", "min_format": 84, "max_format": 84}}))

textures, mappings = {}, []
for key, (color, name) in items.items():
    n = key + "_grappling_hook"
    java.writestr(f"assets/grapple/items/{n}.json", json.dumps(
        {"model": {"type": "minecraft:model", "model": f"grapple:item/{n}"}}))
    java.writestr(f"assets/grapple/models/item/{n}.json", json.dumps(
        {"parent": "minecraft:item/handheld", "textures": {"layer0": f"grapple:item/{n}"}}))
    java.writestr(f"assets/grapple/textures/item/{n}.png", png(color))
    bedrock.writestr(f"textures/items/{n}.png", png(color))
    textures[f"grapple.{key}"] = {"textures": f"textures/items/{n}"}
    mappings.append({"type": "definition", "model": f"grapple:{n}",
                     "bedrock_identifier": f"grapple:{n}", "display_name": name,
                     "bedrock_options": {"icon": f"grapple.{key}", "display_handheld": True}})

bedrock.writestr("textures/item_texture.json", json.dumps(
    {"resource_pack_name": "grapple", "texture_name": "atlas.items", "texture_data": textures}))
bedrock.writestr("manifest.json", json.dumps({
    "format_version": 2,
    "header": {"name": "Greifhaken", "description": "Greifhaken", "uuid": str(uuid.uuid4()),
               "version": [1, 0, 0], "min_engine_version": [1, 21, 0]},
    "modules": [{"type": "resources", "uuid": str(uuid.uuid4()), "version": [1, 0, 0]}]}))

with open("packs/geyser_mappings.json", "w") as f:
    json.dump({"format_version": 2, "items": {"minecraft:fishing_rod": mappings}}, f, indent=2)
java.close()
bedrock.close()
