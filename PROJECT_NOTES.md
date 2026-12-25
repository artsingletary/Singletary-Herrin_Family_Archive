# Singletary-Herrin Family Archive

## Project Purpose

Develop and maintain a genealogy website documenting the
Singletary and Herrin families through individual biographies,
family relationships, photographs, historical documents,
cemetery listings, family stories, and source citations.

## Repository Architecture

- Python generates the static website.
- Jinja2 templates control website presentation.
- JSON files are the authoritative genealogical data.
- GitHub provides version control.
- GitHub Pages hosts the generated website.
- OneDrive provides shared local media storage.
- AWS S3 and CloudFront deliver published media.

## Repository Structure

| Path | Purpose |
| --- | --- |
| build_site.py | Static website generation |
| validate_data.py | Person record validation |
| sync_media.py | AWS media synchronization |
| deploy.py | Website deployment utility |
| sort_people.py | Person record sorting |
| sort_sources.py | Source record sorting |
| check_story_sources.py | Story source checking |
| data/people.json | Individual profiles |
| data/sources.json | Historical source records |
| data/photos.json | Photograph metadata |
| data/stories.json | Family history stories |
| data/cemeteries.json | Cemetery and burial records |
| templates/ | Jinja2 HTML templates |
| static/ | Static website assets |
| docs/ | Generated website |
| photos/ | Shared photograph storage |
| documents/ | Shared historical document storage |
| requirements.txt | Python dependencies |
| PROJECT_NOTES.md | Project standards and procedures |

## Authoritative Data

JSON files in the data directory are the authoritative
genealogical records.

Generated HTML files must not be edited directly.
Make corrections to the JSON data, Python code, or Jinja2
templates and regenerate the website.

Review current repository files before proposing changes.
Do not assume older copies represent the current implementation.

## Genealogy Research Standards

- Never invent names, dates, locations, or relationships.
- Distinguish documented facts from research conclusions.
- Identify uncertain information and conflicting evidence.
- Preserve historical spellings and name variations.
- Do not establish parent-child relationships without evidence.
- Document the sources supporting genealogical conclusions.
- Do not silently resolve conflicting historical records.
- Preserve intentional cemetery-only records.
- Do not treat missing information as evidence of an event.

## Person Profile Schema

Every person record must contain the following core fields.

```json
{
  "id": "example-person-1850",
  "first_name": "Example",
  "middle_name": "",
  "last_name": "Person",
  "birth_year": null,
  "birth_date": null,
  "birth_place": null,
  "death_year": null,
  "death_date": null,
  "death_place": null,
  "father": null,
  "mother": null,
  "spouses": [],
  "family_lines": [
    "herrin"
  ],
  "biography": []
}
```

### Core Field Standards

- Person IDs must be unique and stable.
- First and last names must be nonempty strings.
- Unknown middle names use an empty string.
- Birth and death years use integers or null.
- Exact dates use YYYY-MM-DD or null.
- Unknown locations use null.
- Father and mother contain person IDs or null.
- Spouses contain a list of person IDs.
- Family lines contain singletary, herrin, or both.
- Biographies contain a list of paragraph strings.
- Unknown information must not be invented.

A null parent reference means no linked parent profile exists.
Known parent names may still be documented in the biography.

### Optional Person Fields

Include optional fields only when meaningful information exists.

| Field | Purpose |
| --- | --- |
| nickname | Known nickname |
| suffix | Name suffix, such as Sr. or Jr. |
| alternate_names | Historical name variations |
| birth_year_approximate | Estimated birth year indicator |
| death_year_approximate | Estimated death year indicator |
| death_before | Known upper limit for death year |
| living | Explicit living-person indicator |
| profile_photo | Profile photograph filename |
| burial_place | Known burial location |
| military_service | List of military service records |
| external_relatives | Family information outside linked profiles |

Do not add empty optional military service sections or null
profile photograph fields.

Review existing records and templates before introducing
additional optional fields.

### Generated Fields and Relationships

The website-generation code derives:

- Display names
- Lifespan labels
- Children
- Siblings
- Linked family relationships

Do not store redundant display_name or years fields.

Children are derived from father and mother references in
individual person records.

Do not introduce new parents or children lists.

Existing legacy fields may be retained temporarily when
necessary to preserve unresolved historical information.

### Naming Standards

- Women are generally listed under their maiden or birth surname.
- Married surnames may appear in biographies and alternate names.
- Do not assume a maiden surname when it is unknown.
- Cemetery display names may include married surnames.
- Use nickname and suffix fields rather than custom display names.
- Preserve existing person IDs when names or dates are corrected.

### Living Individuals

Protect the privacy of living and potentially living individuals.

When inclusion is appropriate, generally limit information to:

- Name
- Birth year, when appropriate
- Established family relationships

Do not add unnecessary exact birth dates, addresses,
photographs, or personal information.

### Profile Presentation

The Family Tree person selection dropdown and family
profile lists use consistent name and lifespan formatting.

- Sort alphabetically by last name, then first name,
  then birth year.
- Place unknown birth years last when resolving name ties.
- Display names in natural first-name-first order.
- Enclose lifespan labels in parentheses when available.
- Omit parentheses when no lifespan information is available.
- Preserve maiden names, nicknames, and suffixes.

Use the centralized sort_people_by_name() function in
build_site.py for the initial alphabetical ordering.
Templates should not override this ordering by sorting
on display_name.

Family profile lists retain their interactive sorting
options and Direct Ancestors Only filter.

Military Service sections are displayed only when a
person has military service information.

## Historical Sources

Historical sources are maintained in data/sources.json.

Review existing source records before adding new entries.

Source records should identify the historical document,
associated individuals, relevant dates and locations,
information supported, and associated document filenames.

Obituary descriptions should identify the newspaper when known.

Death certificates and obituaries should generally be associated
with the individual who is the subject of the record, rather than
every relative mentioned in the document.

Biographies may still use those records to document relationships.

Preserve text-only sources when document images are unavailable.

## Photograph Standards

Photograph metadata is maintained in data/photos.json.

- Use lowercase filenames with underscores.
- Use caption for visible photograph descriptions.
- Preserve original photograph identification information.
- Associate photographs with positively identified individuals.
- Do not assume the identity of unidentified people.
- Grave photographs belong in photos/, not documents/.
- Grave photograph records use type: grave.
- Grave photograph captions include the cemetery name.

## Historical Document Standards

Historical document images are stored in documents/.

- Use lowercase filenames with underscores.
- Prefix historical document filenames with a four-digit year
  when the year is known.
- Use descriptive filenames.
- Avoid unnecessary duplicate media files.

Example:

1850_census_daniel_herrin_family.jpg

## Cemetery Standards

Cemetery and burial records are maintained in
data/cemeteries.json.

- Preserve cemetery-only burial records.
- Link a burial using person_id when a profile exists.
- Do not invent a person ID for an uncreated profile.
- Preserve Find a Grave memorial links.
- Use historical cemetery names followed by current names
  in parentheses when appropriate.
- Preserve documented burial name variations.
- Distinguish confirmed burial locations from research leads.

## Family Stories

Family history stories are maintained in data/stories.json.

- Associate relevant people and historical sources.
- Clearly distinguish documented history from interpretation.
- Preserve source attribution.
- Identify research that remains in progress.
- Do not present historical illustrations as photographs of
  specific relatives unless their identification is established.

## Media Storage

Photographs and historical documents are maintained outside Git.

The local photos/ and documents/ directories are symbolic links
to shared OneDrive genealogy media directories.

GitHub stores code, JSON metadata, templates, and generated HTML.

AWS S3 stores published photographs and historical documents.
CloudFront provides public media delivery.

AWS configuration:

- Profile: genealogy-archive
- Region: us-east-2
- Bucket: singletary-herrin-archive-media
- CloudFront: https://d19qead08pko0m.cloudfront.net

Do not commit photograph or historical document files to GitHub.

Do not delete remote media automatically during synchronization.

### Media Synchronization

Preview proposed uploads:

```bash
python sync_media.py
```

Upload media:

```bash
python sync_media.py --upload
```

Run another preview afterward to verify synchronization.

Media uploads are unnecessary for text-only changes.

## Development Environment

The repository is maintained on both the Mac Studio and MacBook.

Each computer has:

- A local Git repository
- A local Python virtual environment
- Shared genealogy media through OneDrive
- AWS command-line configuration

Use the sh-env shell shortcut to enter the project environment.

Synchronize Git and OneDrive before switching computers.
Avoid simultaneous modifications to shared media.

## Standard Development Workflow

### 1. Synchronize Repository

```bash
git status
git pull --ff-only
```

### 2. Review Existing Data

Inspect relevant JSON records, source evidence, templates,
and Python code before making changes.

Preserve existing functionality and unrelated records.

### 3. Make Changes

Update the authoritative JSON files, templates, or Python code.

### 4. Validate Data

```bash
python validate_data.py
```

Resolve structural errors before publishing.

Research warnings must be reviewed but do not necessarily
prevent publication.

### 5. Synchronize Media When Required

```bash
python sync_media.py
python sync_media.py --upload
python sync_media.py
```

### 6. Build Website

```bash
python build_site.py
```

### 7. Review Locally

```bash
python -m http.server 8000 --directory docs
```

Open http://localhost:8000 in a browser.

Verify affected biographies, family relationships,
photographs, historical documents, and navigation.

### 8. Review Git Changes

```bash
git status --short
git diff --check
git diff --stat
```

Review new and modified files before staging.

### 9. Commit and Push

Stage the intended files, including generated HTML.

Verify staged changes and ensure media files are not tracked.

```bash
git diff --cached --check
git ls-files -- photos documents docs/photos docs/documents
```

The media tracking check should return no files.

Create a descriptive commit and push to GitHub.

### 10. Verify Repository Synchronization

```bash
git fetch origin
git status
git log -1 --oneline HEAD
git log -1 --oneline origin/main
```

Confirm the working tree is clean and local and remote
commit hashes match.

## Data Validation

The validate_data.py utility currently validates people.json.

It checks:

- Required person fields
- Unique person IDs
- Core field data types
- Date formatting
- Birth and death year consistency
- Parent references
- Spouse references and reciprocity
- Valid family lines
- Military service structure
- Legacy fields and unresolved child references

The validator is read-only.

It returns a nonzero exit status when structural errors exist.

Source, photograph, cemetery, and story validation may be
expanded in future development.

## Outstanding Research and Data Warnings

Baseline established December 24, 2026:

- Person profiles: 257
- Direct ancestors: 42
- Structural validation errors: 0
- Research and data warnings: 7

### Marie Richmond Evans

Person ID: marie-richmond-1926

- Maiden surname remains uncertain.
- Legacy children field temporarily retained.
- Charles Richmond profile not yet created.
- Donald Ray Richmond profile not yet created.
- Freddie Evans profile not yet created.
- Willie Evans Jr. profile not yet created.

Review historical records and living-person privacy before
creating additional profiles.

### Ann D. Unknown

Person ID: ann-d-unknown-1774

- Reported marriage to Levi J. Knight requires verification.
- Existing unresolved spouse reference retained.

### Zilpha Williams

Person ID: zilpha-williams-1825

- Joseph J. Cohen spouse profile not yet created.
- Existing unresolved spouse reference retained.

### Eliza Singletary

Person ID: eliza-singletary

- Conflicting middle initials remain unresolved.
- Historical name variations preserved.

Do not delete unresolved historical information merely to
eliminate validation warnings.

## Development Principles

- Standardize data rather than unnecessarily complicating code.
- Preserve backward compatibility where practical.
- Keep person IDs stable.
- Make targeted, verifiable changes.
- Validate before publishing.
- Maintain consistent conventions across both family archives.
- Update this document when project standards change.
