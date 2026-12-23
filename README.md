# File Manifest

An offline Python command-line tool for recording and verifying SHA-256 checksums of files in a directory. It uses only the standard library.

## Usage

Requires Python 3.10 or newer.

```sh
python manifest.py create ./my-folder > checksums.json
python manifest.py verify ./my-folder checksums.json
python -m unittest -v
```

Keep the manifest outside the directory being checked. Verification reports missing, changed, and unexpected files and returns a nonzero exit status if differences are found. Symbolic links are skipped. Checksums detect changes but do not authenticate a manifest.

## License

MIT. See LICENSE.
