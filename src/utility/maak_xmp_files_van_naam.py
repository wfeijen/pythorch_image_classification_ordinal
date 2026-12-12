import re
from pathlib import Path
from xml.sax.saxutils import escape

GENDER_MAP = {
    0: "male",
    1: "female",
}

RACE_MAP = {
    0: "White",
    1: "Black",
    2: "Asian",
    3: "Indian",
    4: "Others",
}

# Matcht exact: [age]_[gender]_[race]_[date&time] (bijv. 34_1_2_20170109142408075)
FILENAME_RE = re.compile(r"^(\d+)_([01])_([0-4])_(.+)$")


def get_age_group(age: int) -> str:
    """Bepaalt het 10-jaarssegment (0-9, 10-19, ..., 110-119) voor leeftijd 0..116."""
    if not 0 <= age <= 116:
        raise ValueError(f"Leeftijd {age} valt buiten 0..116")
    start = (age // 10) * 10
    return f"{start}-{start + 9}"


def parse_face_filename(jpg_path: Path) -> tuple[int, int, int, str] | None:
    """Leest age, gender, race en date&time uit [age]_[gender]_[race]_[date&time].jpg."""
    match = FILENAME_RE.match(jpg_path.stem)
    if not match:
        return None
    age = int(match.group(1))
    gender = int(match.group(2))
    race = int(match.group(3))
    datetime_str = match.group(4)
    return age, gender, race, datetime_str


def build_xmp(age: int, gender: int, race: int) -> str:
    """Genereert XMP-XML met hiërarchisch agegroup/age en platte gender/race subjects."""
    age_group = get_age_group(age)
    hierarchical_subject = f"agegroup/{age_group}|{age}"
    flat_subjects = [GENDER_MAP[gender], RACE_MAP[race]]

    flat_xml = "\n".join(f"          <rdf:li>{escape(item)}</rdf:li>" for item in flat_subjects)

    return f"""<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="UTKFace XMP Generator">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
        xmlns:dc="http://purl.org/dc/elements/1.1/"
        xmlns:lr="http://ns.adobe.com/lightroom/1.0/">
      <dc:subject>
        <rdf:Bag>
{flat_xml}
        </rdf:Bag>
      </dc:subject>
      <lr:hierarchicalSubject>
        <rdf:Bag>
          <rdf:li>{escape(hierarchical_subject)}</rdf:li>
        </rdf:Bag>
      </lr:hierarchicalSubject>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>
"""


def generate_xmp_files(folder: str, recursive: bool = False) -> None:
    root = Path(folder)
    if not root.is_dir():
        raise NotADirectoryError(f"Map bestaat niet: {folder}")

    iterator = root.rglob("*") if recursive else root.glob("*")
    jpg_files = sorted(p for p in iterator if p.is_file() and p.suffix.lower() == ".jpg")

    written = 0
    skipped = 0

    for jpg_path in jpg_files:
        parsed = parse_face_filename(jpg_path)
        if parsed is None:
            print(f"[OVERGESLAGEN] Ongeldig naamformaat: {jpg_path.name}")
            skipped += 1
            continue

        age, gender, race, _dt = parsed
        try:
            xmp_text = build_xmp(age=age, gender=gender, race=race)
        except ValueError as err:
            print(f"[FOUT] {jpg_path.name}: {err}")
            skipped += 1
            continue

        xmp_path = jpg_path.with_suffix(".xmp")
        xmp_path.write_text(xmp_text, encoding="utf-8")
        written += 1

    print(f"Voltooid: {written} .xmp-bestanden geschreven, {skipped} overgeslagen.")


if __name__ == "__main__":
    # Pas dit pad aan naar jouw map met gezichtsfoto's
    generate_xmp_files(
        "/home/willem/Data_neurale_netwerken/classificatie_arbitrair_onderscheid/ontwikkel/gedownload/part3",
        recursive=False,
    )
