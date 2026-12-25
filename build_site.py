import json
import shutil
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


# --------------------------------------------------
# File locations
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "people.json"
SOURCES_FILE = BASE_DIR / "data" / "sources.json"
PHOTOS_FILE = BASE_DIR/ "data"/ "photos.json"
STORIES_FILE = BASE_DIR / "data" / "stories.json"
REUNIONS_FILE = BASE_DIR / "data" / "reunions.json"

TEMPLATE_DIR = BASE_DIR / "templates"
# Create output folders
OUTPUT_DIR = BASE_DIR / "docs"
PEOPLE_DIR = OUTPUT_DIR / "people"
# Copy static files such as CSS and JavaScript
STATIC_DIR = BASE_DIR / "static"
OUTPUT_STATIC_DIR = OUTPUT_DIR / "static"

if OUTPUT_STATIC_DIR.exists():
    shutil.rmtree(OUTPUT_STATIC_DIR)

shutil.copytree(STATIC_DIR, OUTPUT_STATIC_DIR)

# --------------------------------------------------
# Media files are hosted on AWS S3 / CloudFront
# --------------------------------------------------
# Photographs and historical documents are served
# through CloudFront rather than copied into docs/.

# --------------------------------------------------
# Load family data
# --------------------------------------------------

with open(DATA_FILE, "r", encoding="utf-8") as file:
    people = json.load(file)
with open(SOURCES_FILE, "r", encoding="utf-8") as file:
    sources = json.load(file)
with open(PHOTOS_FILE, encoding="utf-8") as file:
    photos = json.load(file)
with open(STORIES_FILE, "r", encoding="utf-8") as file:
    stories = json.load(file)
with open(REUNIONS_FILE, "r", encoding="utf-8") as file:
    reunions = json.load(file)

# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def get_full_name(person):
    first = person["first_name"]
    middle = person.get("middle_name")
    nickname = person.get("nickname")
    last = person["last_name"]
    suffix = person.get("suffix")

    name_parts = [first]

    if middle:
        name_parts.append(middle)

    if nickname:
        name_parts.append(f'"{nickname}"')

    name_parts.append(last)

    name = " ".join(name_parts)

    if suffix:
        name += f" {suffix}"

    return name


def get_years(person):
    birth = person.get("birth_year")
    death = person.get("death_year")
    death_before = person.get("death_before")

    if birth and death:
        return f"{birth}–{death}"

    if birth:
        return f"Born {birth}"

    if death_before:
        return f"Died before {death_before}"

    return ""


def get_children(person_id):
    children = []

    for person in people:
        if (
            person.get("father") == person_id
            or person.get("mother") == person_id
        ):
            children.append(person)

    return children


def get_siblings(person):
    siblings = []

    father_id = person.get("father")
    mother_id = person.get("mother")

    for other_person in people:

        # Don't include the person themself
        if other_person["id"] == person["id"]:
            continue

        # Only compare actual parent IDs
        same_father = (
            bool(father_id)
            and other_person.get("father") == father_id
        )

        same_mother = (
            bool(mother_id)
            and other_person.get("mother") == mother_id
        )

        if same_father or same_mother:
            siblings.append(other_person)

    return siblings


def get_sources(person_id):
    person_sources = []

    for source in sources:
        if person_id in source.get("people", []) and source.get("show_on_profiles", True):
            person_sources.append(source)

    person_sources.sort(
        key=lambda source: source.get("date") or "9999"
    )

    return person_sources


def get_photos(person_id):
    person_photos = []

    for photo in photos:
        if (
            person_id in photo.get("people", [])
            and photo.get("type") != "grave"
        ):
            person_photos.append(photo)

    return person_photos


def get_grave_photos(person_id):
    grave_photos = []

    for photo in photos:
        if (
            person_id in photo.get("people", [])
            and photo.get("type") == "grave"
        ):
            grave_photos.append(photo)

    return grave_photos


def format_date(date_string):

    if not date_string:
        return None

    year, month, day = date_string.split("-")

    months = {
        "01": "January",
        "02": "February",
        "03": "March",
        "04": "April",
        "05": "May",
        "06": "June",
        "07": "July",
        "08": "August",
        "09": "September",
        "10": "October",
        "11": "November",
        "12": "December"
    }

    month_name = months[month]

    return f"{month_name} {int(day)}, {year}"

# --------------------------------------------------
# Prepare family data
# --------------------------------------------------

people_by_id = {}

for person in people:
    person["display_name"] = get_full_name(person)
    person["years"] = get_years(person)

    person["display_birth_date"] = format_date(person.get("birth_date"))
    person["display_death_date"] = format_date(person.get("death_date"))

    people_by_id[person["id"]] = person


# --------------------------------------------------
# Identify direct ancestors
# --------------------------------------------------

ROOT_PERSON_ID = "arthur-singletary-jr"


def get_direct_ancestor_ids(person_id):
    """
    Return the IDs of all recorded direct ancestors.

    Follows father and mother relationships recursively.
    Each ancestor is included only once.
    """

    ancestors = set()
    visited = {person_id}
    pending = [person_id]

    while pending:
        current_id = pending.pop()
        current = people_by_id.get(current_id)

        if current is None:
            raise ValueError(
                f"Missing person profile: {current_id}"
            )

        for relationship in ("father", "mother"):
            parent_id = current.get(relationship)

            if not parent_id:
                continue

            if parent_id not in people_by_id:
                raise ValueError(
                    f"Missing {relationship} profile "
                    f"{parent_id} for {current_id}"
                )

            if parent_id in visited:
                continue

            visited.add(parent_id)
            ancestors.add(parent_id)
            pending.append(parent_id)

    return ancestors


direct_ancestor_ids = get_direct_ancestor_ids(ROOT_PERSON_ID)

print(f"Direct ancestors identified: {len(direct_ancestor_ids)}")



# --------------------------------------------------
# Load cemetery data before generating person pages
with open(BASE_DIR / "data" / "cemeteries.json", "r", encoding="utf-8") as file:
    cemeteries = json.load(file)

burial_by_person_id = {}

for cemetery in cemeteries:
    for burial in cemetery.get("burials", []):
        person_id = burial.get("person_id")

        if person_id:
            if person_id in burial_by_person_id:
                raise ValueError(f"Duplicate burial assignment: {person_id}")

            burial_by_person_id[person_id] = cemetery

# Set up Jinja templates
# --------------------------------------------------

environment = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR)
)
environment.globals["media_url"] = "https://d19qead08pko0m.cloudfront.net"
environment.filters["format_date"] = format_date

index_template = environment.get_template("index.html")
person_template = environment.get_template("person.html")
family_template = environment.get_template("family.html")
tree_template = environment.get_template("family-tree.html")
gallery_template = environment.get_template("photos.html")
documents_template = environment.get_template("documents.html")
stories_template = environment.get_template("stories.html")
story_template = environment.get_template("story.html")
reunions_template = environment.get_template("reunions.html")

# --------------------------------------------------
# Create output folders
# --------------------------------------------------

OUTPUT_DIR.mkdir(exist_ok=True)
PEOPLE_DIR.mkdir(exist_ok=True)

# --------------------------------------------------
# Sort people alphabetically by last name
# --------------------------------------------------

def sort_people_by_name(people_list):
    return sorted(
        people_list,
        key=lambda person: (
            (person.get("last_name") or "").strip().casefold(),
            (person.get("first_name") or "").strip().casefold(),
            person.get("birth_year") if person.get("birth_year") is not None else 9999
        )
    )


# --------------------------------------------------
# Organize people by family line
# --------------------------------------------------

# Sort all family members alphabetically
all_people_sorted = sort_people_by_name(people)

# Herrin family
herrin_people = sort_people_by_name([
    person for person in people
    if "herrin" in person.get("family_lines", [])
])

# Singletary family
singletary_people = sort_people_by_name([
    person for person in people
    if "singletary" in person.get("family_lines", [])
])


# --------------------------------------------------
# Generate index.html
# --------------------------------------------------

html = index_template.render(
    people=people,
    herrin_people=herrin_people,
    singletary_people=singletary_people
)

index_file = OUTPUT_DIR / "index.html"

with open(index_file, "w", encoding="utf-8") as file:
    file.write(html)


# --------------------------------------------------
# Generate Family Tree page
# --------------------------------------------------
# Prepare family relationships for the interactive tree
tree_people = []

for person in people:
    tree_people.append({
        "id": person["id"],
        "name": person["display_name"],
        "years": person["years"],
        "birth_year": person.get("birth_year"),
        "father": person.get("father"),
        "mother": person.get("mother"),
        "spouses": person.get("spouses", []),
        "family_lines": person.get("family_lines", [])
    })

tree_html = tree_template.render(
    people=all_people_sorted,
    people_by_id=people_by_id,
    tree_root=people_by_id.get("everett-darling"),
    tree_children=get_children("everett-darling"),
    tree_people_json=json.dumps(tree_people)
)

tree_file = OUTPUT_DIR / "family-tree.html"

with open(tree_file, "w", encoding="utf-8") as file:
    file.write(tree_html)



# --------------------------------------------------
# Generate family pages
# --------------------------------------------------

family_pages = [
    {
        "family_name": "Herrin",
        "people": herrin_people,
        "filename": "herrin-family.html"
    },
    {
        "family_name": "Singletary",
        "people": singletary_people,
        "filename": "singletary-family.html"
    },
    {
        "family_name": "All",
        "people": all_people_sorted,
        "filename": "all-family.html"
    }
]


for family in family_pages:

    html = family_template.render(
        family_name=family["family_name"],
        family_people=family["people"],
        people_by_id=people_by_id,
	    direct_ancestor_ids=direct_ancestor_ids
    )

    family_file = OUTPUT_DIR / family["filename"]

    with open(family_file, "w", encoding="utf-8") as file:
        file.write(html)


# --------------------------------------------------
# Generate Family Photo Gallery
# --------------------------------------------------

gallery_photos = []

for photo in photos:
    gallery_photo = photo.copy()

    # Identify people associated with the photograph
    photo_people = [
        people_by_id[person_id]
        for person_id in photo.get("people", [])
        if person_id in people_by_id
    ]

    gallery_photo["people_details"] = photo_people

    # Determine which family lines the photo belongs to
    family_lines = set()

    for person in photo_people:
        family_lines.update(person.get("family_lines", []))

    gallery_photo["family_lines"] = sorted(family_lines)

    gallery_photos.append(gallery_photo)


# --------------------------------------------------
# Sort gallery photographs
# Regular photographs first, gravestones last
# --------------------------------------------------

gallery_photos.sort(
    key=lambda photo: (
        photo.get("type") == "grave",
        (photo.get("title") or "").casefold()
    )
)


# Render the gallery page
html = gallery_template.render(
    gallery_photos=gallery_photos
)

gallery_file = OUTPUT_DIR / "photos.html"

with open(gallery_file, "w", encoding="utf-8") as file:
    file.write(html)


# --------------------------------------------------
# Generate Historical Documents Page
# --------------------------------------------------

document_sources = []

for source in sources:

    # Only include records with attached document files
    if not source.get("documents"):
        continue

    document_source = source.copy()

    # Find family members associated with this source
    source_people = [
        people_by_id[person_id]
        for person_id in source.get("people", [])
        if person_id in people_by_id
    ]

    document_source["people_details"] = source_people

    document_source["people_names"] = [
        person["display_name"]
        for person in source_people
    ]

    document_sources.append(document_source)


# Sort documents by date, then title
document_sources.sort(
    key=lambda source: (
        source.get("date") or "9999",
        (source.get("title") or "").casefold()
    )
)



# Standardize document categories for filtering

def get_document_category(source_type):
    value = (source_type or "").strip().lower()
    value = value.replace("_", " ").replace("-", " ")

    if "census" in value:
        return "Census"
    elif "birth" in value or "stillbirth" in value:
        return "Birth Records"
    elif "death" in value or "cemetery" in value:
        return "Death & Burial"
    elif "marriage" in value:
        return "Marriage Records"
    elif "draft" in value or "military" in value:
        return "Military Records"
    elif "obituary" in value or "newspaper" in value:
        return "Newspapers & Obituaries"
    elif "city directory" in value:
        return "City Directories"
    elif "land" in value:
        return "Land Records"
    elif "pension" in value:
        return "Pension Records"
    elif "voter" in value:
        return "Voter Registration"
    elif "published" in value:
        return "Published Histories"

    return "Other Records"


for source in document_sources:
    source["category"] = get_document_category(
        source.get("type")
    )


document_types = sorted({
    source["category"]
    for source in document_sources
})



# Render the Documents page
html = documents_template.render(
    document_sources=document_sources,
    document_types=document_types
)

documents_file = OUTPUT_DIR / "documents.html"

with open(documents_file, "w", encoding="utf-8") as file:
    file.write(html)


# Render the Privacy Notice page
privacy_template = environment.get_template("privacy.html")

html = privacy_template.render()

privacy_file = OUTPUT_DIR / "privacy.html"

with open(privacy_file, "w", encoding="utf-8") as file:
    file.write(html)

# --------------------------------------------------
# Generate Family Reunions Page
# --------------------------------------------------

html = reunions_template.render(
    reunions=reunions
)

reunions_file = OUTPUT_DIR / "reunions.html"

with open(reunions_file, "w", encoding="utf-8") as file:
    file.write(html)


# --------------------------------------------------
# Generate Family Stories Page
# --------------------------------------------------

# Only show stories that are ready for publication
published_stories = [
    story for story in stories
    if story.get("status", "").lower() == "published"
]

# Sort published stories alphabetically by title
published_stories.sort(
    key=lambda story: story.get("title", "").casefold()
)

# Generate the Stories landing page
html = stories_template.render(
    stories=published_stories
)

stories_file = OUTPUT_DIR / "stories.html"

with open(stories_file, "w", encoding="utf-8") as file:
    file.write(html)


# --------------------------------------------------
# Generate Individual Story Pages
# --------------------------------------------------

# Create the folder for individual stories
STORIES_OUTPUT_DIR = OUTPUT_DIR / "stories"

# Remove previously generated story pages
if STORIES_OUTPUT_DIR.exists():
    shutil.rmtree(STORIES_OUTPUT_DIR)

# Recreate the folder for published stories
STORIES_OUTPUT_DIR.mkdir(exist_ok=True)

# Build a lookup of sources by ID
sources_by_id = {
    source["id"]: source
    for source in sources
}

# Generate a page for each published story
for story in published_stories:

    # Identify family members associated with the story
    story_people = [
        people_by_id[person_id]
        for person_id in story.get("people", [])
        if person_id in people_by_id
    ]

    # Identify historical sources associated with the story
    story_sources = [
        sources_by_id[source_id]
        for source_id in story.get("sources", [])
        if source_id in sources_by_id
    ]

    # Create a copy so we don't modify stories.json data
    story_data = story.copy()
    story_data["people_details"] = story_people
    story_data["source_details"] = story_sources
    story_data["sections"] = [dict(section, source_details=[sources_by_id[source_id] for source_id in section.get("sources", []) if source_id in sources_by_id]) for section in story.get("sections", [])]

    # Render the individual story
    html = story_template.render(
        story=story_data
    )

    # Save the HTML file
    story_file = STORIES_OUTPUT_DIR / f"{story['id']}.html"

    with open(story_file, "w", encoding="utf-8") as file:
        file.write(html)

# --------------------------------------------------
# Generate individual person pages
# --------------------------------------------------

for person in people:

    # Find father
    father = None

    father_id = person.get("father")

    if father_id:
        father = people_by_id.get(father_id)


    # Find mother
    mother = None

    mother_id = person.get("mother")

    if mother_id:
        mother = people_by_id.get(mother_id)


    # Resolve a mother whose profile belongs to another archive
    external_mother = None

    for relative in person.get("external_relatives", []):
        if relative.get("relationship") == "mother":
            external_mother = relative
            break

    # Find spouse or spouses
    spouses = []

    for spouse_id in person.get("spouses", []):
        spouse = people_by_id.get(spouse_id)

        if spouse:
            spouses.append(spouse)


    # Find children
    children = get_children(person["id"])
    person_sources = get_sources(person["id"])
    siblings = get_siblings(person)
    person_photos = get_photos(person["id"])
    grave_photos = get_grave_photos(person["id"])
    # Find published family stories associated with this person
    related_stories = [
        story for story in published_stories
        if person["id"] in story.get("people", [])
    ]

    # Send all of this information to person.html
    html = person_template.render(
        person=person,
        father=father,
        mother=mother,
        external_mother=external_mother,
        spouses=spouses,
        children=children,
        siblings=siblings,
        sources=person_sources,
        photos=person_photos,
        grave_photos=grave_photos,
        cemetery=burial_by_person_id.get(person['id']),
        related_stories=related_stories,
    )


    # Create the person's HTML file
    output_file = PEOPLE_DIR / f"{person['id']}.html"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(html)


# --------------------------------------------------
# Generate Cemetery Pages
# --------------------------------------------------

CEMETERIES_FILE = BASE_DIR / "data" / "cemeteries.json"
CEMETERIES_DIR = OUTPUT_DIR / "cemeteries"


CEMETERIES_DIR.mkdir(exist_ok=True)

# Generate the main Cemetery Directory
cemeteries_template = environment.get_template("cemeteries.html")

directory_html = cemeteries_template.render(
    cemeteries=sorted(
        cemeteries,
        key=lambda cemetery: cemetery["name"].casefold()
    )
)

with open(OUTPUT_DIR / "cemeteries.html", "w", encoding="utf-8") as file:
    file.write(directory_html)

cemetery_template = environment.get_template("cemetery.html")

for cemetery in cemeteries:
    burials = []

    for burial in cemetery.get("burials", []):
        burial_record = burial.copy()
        burial_record["person"] = people_by_id.get(
            burial.get("person_id")
        )
        burials.append(burial_record)

    burials.sort(
        key=lambda burial: (
            (
                burial.get("last_name")
                or (
                    burial["person"].get("last_name", "")
                    if burial["person"]
                    else ""
                )
            ).casefold(),
            (
                burial.get("name")
                or (
                    burial["person"]["display_name"]
                    if burial["person"]
                    else ""
                )
            ).casefold()
        )
    )

    html = cemetery_template.render(
        cemetery=cemetery,
        burials=burials
    )

    # Remove trailing whitespace from generated cemetery HTML only.
    html = "\n".join(
        line.rstrip(" \t")
        for line in html.split("\n")
    )

    output_file = CEMETERIES_DIR / f"{cemetery['id']}.html"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(html)


# --------------------------------------------------
# Validate generated person pages
# --------------------------------------------------

missing_profiles = [
    person["id"]
    for person in people
    if not (PEOPLE_DIR / f"{person['id']}.html").is_file()
]

if missing_profiles:
    for person_id in missing_profiles:
        print(f"ERROR: Missing profile page: {person_id}")

    raise SystemExit(
        f"Build validation failed: {len(missing_profiles)} missing profiles."
    )

print(f"PASS: All {len(people)} person profiles generated.")


# --------------------------------------------------
# Clean trailing whitespace from generated HTML
# --------------------------------------------------

cleaned_files = 0

for html_file in OUTPUT_DIR.rglob("*.html"):
    original = html_file.read_text(encoding="utf-8")

    cleaned = "\n".join(
        line.rstrip()
        for line in original.split("\n")
    )

    if cleaned != original:
        html_file.write_text(cleaned, encoding="utf-8")
        cleaned_files += 1

print(f"Cleaned trailing whitespace in {cleaned_files} HTML files.")


# --------------------------------------------------
# Finished
# --------------------------------------------------

print()
print("SINGLETARY-HERRIN FAMILY ARCHIVE")
print("================================")
print()
print("Website created successfully.")
print(f"Home page: {index_file}")
print(f"Person pages created: {len(people)}")
