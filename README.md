# EncodeLab — Base64 Encoder/Decoder with Detection

A beginner-friendly local web project for encoding, decoding and identifying:
- Base64
- Base32
- Hexadecimal
- URL encoding

## Requirements
- Python 3.8 or newer
- No pip packages required (uses Python standard library only)

## Run on Windows
1. Extract the ZIP file.
2. Open the folder.
3. In File Explorer, click the address bar, type `cmd`, and press Enter.
4. Run:

   ```bash
   python app.py
   ```

5. Open this address in your browser: http://127.0.0.1:8000
6. To stop the server, return to Command Prompt and press `Ctrl + C`.

If `python` is not recognized, try `py app.py`.

## Run on Linux / macOS
```bash
python3 app.py
```
Then open http://127.0.0.1:8000.

## Features
- Encode and decode all four formats.
- Auto-detection for decoding with ambiguity warnings.
- UTF-8 text support; non-UTF-8 decoded bytes are displayed as hex.
- Copy output, clear fields, and move output back to input.
- Responsive dark interface.
- 1 MB input limit.
- Runs locally; no cloud service, database, or third-party package.

## Important concept
Encoding is not encryption. It changes how data is represented; it does not protect secrets or passwords.
