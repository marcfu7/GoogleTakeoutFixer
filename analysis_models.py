from dataclasses import dataclass


@dataclass
class Album:
    title: str
    description: str
    access: str
    timestamp: int
    media_items: int = 0
    photos: int = 0
    videos: int = 0

    # Integrity
    sidecar_json: int = 0
    media_files: int = 0
    coverage_ratio: float = 0.0


@dataclass
class Folder:
    name: str
    path: str
    media_items: int = 0
    photos: int = 0
    videos: int = 0
    json_files: int = 0
    is_album: bool = False

    # Structure intelligence
    media_json: int = 0
    metadata_json: int = 0
    remember_lists: int = 0
    unknown_json: int = 0

    coverage_ratio: float = 0.0
    integrity: str = ""
    folder_type: str = ""
    assessment: str = ""
    confidence: str = ""


@dataclass
class LibraryInfo:
    oldest_timestamp: int | None = None
    newest_timestamp: int | None = None


@dataclass
class MigrationTarget:
    name: str
    status: str
    reason: str = ""


@dataclass
class RememberRelationship:
    text: str


@dataclass
class AnalysisResult:
    jpg: int = 0
    png: int = 0
    webp: int = 0
    heic: int = 0
    gif: int = 0
    mp4: int = 0
    mov: int = 0

    media_json: int = 0
    albums: int = 0
    remember_lists: int = 0
    unknown_json: int = 0
    media_files: int = 0
    media_without_json: int = 0
    missing_media: int = 0

    # Metadata intelligence
    people_tags: int = 0
    descriptions: int = 0
    gps_locations: int = 0
    whatsapp_media: int = 0
    camera_media: int = 0
    edited_media: int = 0

    # Album intelligence
    album_clean: int = 0
    album_partial: int = 0
    album_broken: int = 0

    # Duplicate intelligence
    duplicate_filenames: int = 0

    # Timeline intelligence
    largest_year: int = 0
    largest_year_count: int = 0

    unknown_files: list = None
    album_names: list = None
    albums_found: list = None
    folders_found: list = None
    migration_targets: list = None
    remember_relationships: list = None
    duplicate_media: list = None
    timeline: dict = None
    recommendations: list = None
    library: LibraryInfo = None

    def __post_init__(self):
        if self.unknown_files is None:
            self.unknown_files = []

        if self.album_names is None:
            self.album_names = []

        if self.albums_found is None:
            self.albums_found = []

        if self.folders_found is None:
            self.folders_found = []

        if self.migration_targets is None:
            self.migration_targets = []

        if self.remember_relationships is None:
            self.remember_relationships = []

        if self.duplicate_media is None:
            self.duplicate_media = []

        if self.timeline is None:
            self.timeline = {}

        if self.recommendations is None:
            self.recommendations = []

        if self.library is None:
            self.library = LibraryInfo()
