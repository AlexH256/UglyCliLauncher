from UglyCliLauncher.storage.extractor import extract_leaf_files_from_jar, Path

extract_leaf_files_from_jar(
    'linux',
    Path('/home/alex/Downloads/lwjgl-3.3.3-natives-linux.jar'),
    Path('/home/alex/test/')
)