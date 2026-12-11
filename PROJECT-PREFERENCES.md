# Confirmed FCC requirements

Confirmed again on 11 December 2026:

- Host the supplied learning resources with the website. Do not link visitors to Google Drive.
- Resource books, images and videos must open in a new tab on the website.
- Apply this to the public GitHub website, as well as portable website downloads.
- Preserve the approved home hero and existing design.
- When sharing the GitHub website, provide https://mujahidzareen.github.io/future-cloud-campus/ rather than the repository URL.

## GitHub hosting

The resource library exceeds GitHub Pages' 1 GB published-site limit. Exact
originals therefore live in the `fcc-resource-assets` branch of this repository,
separate from the `docs` Pages output. The website's resource reader fetches those
GitHub-hosted bytes and displays PDFs, images and videos in its own tab. Files
larger than 40 MB are split losslessly and reassembled by the reader.

`resource_manifest.json` retains original-file provenance and SHA-256 hashes.
The publication workflow downloads from the approved source once, verifies every
file and stores it in GitHub. Visitors do not request Drive URLs. Deploy only
after the complete mirror passes verification. Keep this resource branch out of
Pages artifacts and portable ZIPs; portable editions use the original local files.
