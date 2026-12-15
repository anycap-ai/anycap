# Image Generation

Generate images from text prompts or transform existing images. The `generate` operation supports different **modes** for different input/output modalities:

| Mode | Description |
|------|-------------|
| `text-to-image` | Generate image from text prompt (default) |
| `image-to-image` | Transform or edit a reference image |
| `multi-reference` | Compose a new image from ordered references when the model offers this mode |

When a model supports only one mode, it is inferred automatically. Use `--mode` to explicitly select a mode when the model supports multiple.

## Workflow

```mermaid
graph LR
    A[List models] --> B[Get schema]
    B --> C[Generate]
```

### Step 1: Discover models

```bash
anycap image models
```

Extract model IDs:

```bash
anycap image models | jq -r '.models[].model'
```

To inspect a specific model and its modes:

```bash
anycap image models <model-id>
```

List operations and modes for a model:

```bash
anycap image models <model-id> | jq -r '.model.operations[] | "\(.operation): \(.modes[].mode)"'
```

### Step 2: Check parameter schema (important)

Each model and mode accepts different parameters. Always fetch the schema before calling:

```bash
# All schemas for a model (all modes)
anycap image models <model-id> schema

# Filter by mode
anycap image models <model-id> schema --mode text-to-image

# Filter by operation and mode
anycap image models <model-id> schema --operation generate --mode image-to-image
```

The schema response returns an array of schemas, each tagged with its operation and mode:

```json
{
  "schemas": [
    {
      "operation": "generate",
      "mode": "text-to-image",
      "schema": {
        "model_params": {
          "prompt": {"type": "string", "required": true},
          "aspect_ratio": {"type": "string", "enum": ["1:1", "16:9", "9:16"]},
          "resolution": {"type": "string", "enum": ["2k", "4k"]}
        }
      }
    }
  ]
}
```

List parameter names and types for a specific mode:

```bash
anycap image models <model-id> schema --operation generate --mode image-to-image \
  | jq -r '.schemas[0].schema.model_params | to_entries[] | "\(.key): \(.value.type)"'
```

### Step 3: Generate

The command auto-downloads every generated image to the current directory. Use `-o` for a custom path. When the response contains multiple images, `-o result.webp` saves them as `result_1.webp`, `result_2.webp`, and so on; a single image keeps the exact requested filename.

Transient network or response-read failures and HTTP 408/425/429/5xx are retried automatically, using the same returned image URL for up to three download attempts. These retries do not submit another generation request. Downloads write to a temporary file and replace the destination only after success, so a failed download preserves any existing destination file.

**Best practice:** Always use `-o` with a descriptive filename derived from the prompt context (e.g., `-o hero-banner.png`). Without `-o`, the file gets a generic timestamped name.

#### Text-to-Image (default mode)

Create images from text prompts:

```bash
# Basic text-to-image (mode inferred)
anycap image generate --prompt "a paper crane on a wooden table" --model <model-id>

# With parameters from schema
anycap image generate \
  --prompt "a mountain landscape at sunset" \
  --model <model-id> \
  --param aspect_ratio=16:9 \
  -o landscape.png
```

#### Image-to-Image (edit/transform mode)

Transform or edit an existing image using a text prompt. Pass the reference image via `--param images=`:

```bash
# Edit with local file (auto-uploaded)
anycap image generate \
  --prompt "make it look like a watercolor painting" \
  --model <model-id> \
  --mode image-to-image \
  --param images=./photo.png \
  -o photo-watercolor.png

# Edit with remote URL
anycap image generate \
  --prompt "remove the background" \
  --model <model-id> \
  --mode image-to-image \
  --param images=https://example.com/photo.jpg \
  -o no-bg.png

# Use with annotated image for precise edits
anycap image generate \
  --prompt "#1: Replace the desk with a standing desk. #2: Add a cat. Keep all other elements unchanged." \
  --model <model-id> \
  --mode image-to-image \
  --param images=./workspace-annotated.png \
  -o workspace-v2.png
```

#### Multiple Reference Images

Some models accept multiple reference images for style transfer, composition blending, or subject-driven generation. Pass an array of paths or URLs via JSON array syntax:

```bash
# Multiple local files (each auto-uploaded)
anycap image generate \
  --prompt "combine the architecture style of the first image with the color palette of the second" \
  --model <model-id> \
  --mode image-to-image \
  --param images='["./style-ref.png","./color-ref.png"]' \
  -o blended.png

# Mix of local files and URLs
anycap image generate \
  --prompt "a portrait in the style of the reference images" \
  --model <model-id> \
  --mode image-to-image \
  --param images='["./local-ref.png","https://example.com/style-ref.jpg"]' \
  -o portrait-styled.png
```

Key points:
- Use JSON array syntax `'["path1","path2"]'` -- repeating `--param images=` overwrites rather than appends.
- Local file paths inside the array are auto-uploaded, same as single-file mode.
- Not all models support multiple references. Check the model schema (`image models <model> schema --operation generate --mode image-to-image`) to see if the `images` parameter accepts multiple items.
- When a model does not support multiple images, it typically uses only the first image and ignores the rest.

#### Nano Banana 3 composition, editing and upscaling

Check the connected server for `nano-banana-3` and the requested operation. Use `multi-reference` to compose a new scene from 2–14 images. For a targeted edit, put the opaque base image first and supply a same-size binary PNG mask. White pixels mark the area to edit. Black pixels preserve the original. Choose 1K or 2K for a masked edit.

```bash
anycap image models nano-banana-3 schema --operation generate --mode multi-reference
anycap image generate --model nano-banana-3 --mode multi-reference \
  --prompt "Place the cup from the first image on the desk in the second" \
  --param images='["./cup.png","./desk.png"]' --param format=png -o scene.png

anycap image models nano-banana-3 schema --operation edit
anycap image edit --model nano-banana-3 --prompt "Paint the mug blue" \
  --param images=./scene.png --param mask_url=./mask.png \
  --param resolution=1K --param format=png -o edited.png

anycap image models nano-banana-3 schema --operation upscale
anycap image upscale --model nano-banana-3 --param images=./edited.png \
  --param resolution=2K --param format=png -o enlarged.png
```

For custom dimensions, pass `width` and `height` together and omit `aspect_ratio` and `resolution`. Choose `format=png` with `background=transparent` for transparency. Use `format=svg` to request layers, then check the returned files because the model can return raster previews or fall back to PNG. Use `output_quality` only with `format=jpeg`. Upscaling accepts an image or an ordered array. Omit the prompt, aspect ratio, mask, and custom dimensions for this operation.

#### GPT Image 2.5 and 2.6 controls

For `gpt-image-2.5-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.6-flare`, or `gpt-image-2.6-sunburst`, inspect the live model and selected mode schema before use. Use the model IDs returned by the connected server's catalog.

```bash
anycap image models gpt-image-2.5-flare schema --operation generate --mode text-to-image

# Request two transparent WebP images with explicit output compression
anycap image generate \
  --model gpt-image-2.5-flare \
  --mode text-to-image \
  --prompt "a paper crane isolated on a transparent background" \
  --param background=transparent \
  --param quality=high \
  --param num_images=2 \
  --param format=webp \
  --param output_compression=0 \
  -o paper-crane.webp

anycap image models gpt-image-2.5-sunburst schema --operation generate --mode image-to-image

# Local reference and mask files are both auto-uploaded
anycap image generate \
  --model gpt-image-2.5-sunburst \
  --mode image-to-image \
  --prompt "replace the masked area with a wooden table" \
  --param images=./photo.png \
  --param mask_url=./mask.png \
  --param format=png \
  -o photo-edited.png
```

The mask applies to the first input image. Supply multiple references with the existing `images` JSON array syntax and follow the live schema's input limit. `output_compression` applies to JPEG/WebP, and an explicit `0` is preserved. Use the selected mode schema for allowed quality values, image counts, sizes, and other constraints.

GPT Image 2.6 adds animated GIF output, single-SVG output (text-to-image only), `reasoning_effort` (`low`, `medium`, `high`; independent of `quality`), and an optional `markup_image_url` for image-to-image:

```bash
# Two-frame animated GIF with low planning effort
anycap image generate \
  --model gpt-image-2.6-flare \
  --mode text-to-image \
  --prompt "a red paper crane flapping its wings, flat icon style" \
  --param format=gif \
  --param frame_count=2 \
  --param frame_duration_ms=300 \
  --param reasoning_effort=low \
  -o crane.gif

# Annotation markup: a separate transparent PNG with only the annotations
anycap image generate \
  --model gpt-image-2.6-sunburst \
  --mode image-to-image \
  --prompt "apply the changes marked in the annotations" \
  --param images=./photo.png \
  --param markup_image_url=./annotations.png \
  -o photo-revised.png
```

`markup_image_url` must be a transparent PNG matching the first input image's dimensions; it guides the edit and is not an input image. It cannot be combined with `mask_url`. `frame_count` (2-16) and `frame_duration_ms` (20-2000) require `format=gif`. Transparent output requires PNG or WebP; GPT Image 2.6 also allows GIF, and SVG in text-to-image mode.

### Flags

| Flag | Required | Description |
|------|----------|-------------|
| `--prompt` | yes | Text description of what to generate or how to edit |
| `--model` | yes | Model ID from `image models` |
| `--mode` | no | Mode (e.g. `text-to-image`, `image-to-image`). Inferred if omitted |
| `--param` | no | Parameter as `key=value` (repeatable); discover via `image models <model> schema` |
| `-o, --output` | no | Custom output path (default: current directory) |

### --param value types

Values are auto-parsed as JSON when possible:

| Example | Parsed as |
|---------|-----------|
| `--param aspect_ratio=16:9` | string `"16:9"` |
| `--param duration=5` | number `5` |
| `--param hd=true` | boolean `true` |
| `--param negative_prompt="blurry"` | string `"blurry"` |
| `--param images='["url1","url2"]'` | array `["url1","url2"]` |
| `--param images=/path/to/file.png` | local file (auto-uploaded, wrapped to array) |
| `--param mask_url=/path/to/mask.png` | local file (auto-uploaded when the selected schema marks it as a file-or-url parameter) |

File-or-url parameters (like `images`) accept local file paths or HTTP URLs. Local files are auto-uploaded. If a local path does not exist, the CLI returns an error.

### Output Format

The output is a flat JSON object optimized for agent consumption:

```json
{"status":"success","local_path":"/absolute/path/to/img.png","model":"<model-id>","credits_used":1,"request_id":"req_abc123"}
```

| Field | Description |
|-------|-------------|
| `status` | `"success"` or `"error"` |
| `local_path` | Absolute path to the first downloaded image file |
| `url` | Published URL of the first generated image |
| `outputs` | Present only for multiple images; each entry contains `url` and the downloaded `local_path` |
| `model` | Model ID used |
| `credits_used` | Number of credits consumed |
| `request_id` | Server request ID for debugging |

Extract the local file path:

```bash
anycap image generate --prompt "..." --model <model-id> | jq -r '.local_path'
```

For multiple images, the top-level `url` and `local_path` still identify the first output. Extract all downloaded paths, including the single-image case:

```bash
anycap image generate --prompt "..." --model <model-id> \
  | jq -r 'if .outputs then .outputs[].local_path else .local_path end'
```

### Content safety errors

`CONTENT_REJECTED` means the selected model rejected the prompt or reference
media during its content-safety review. It does not mean that schema-valid
parameters such as aspect ratio, resolution, or format are invalid. Follow the
response `hint`: adjust the prompt or reference media and retry, or select a
different model because safety policies can differ. Do not automatically
submit a parameter-schema bug for this error.

## Complete Example

```bash
# Find models and their modes
anycap image models
anycap image models <model-id> | jq '.model.operations[] | {operation, modes: [.modes[].mode]}'

# Check text-to-image parameters
anycap image models <model-id> schema --mode text-to-image

# Generate text-to-image
anycap image generate \
  --prompt "a watercolor painting of a Japanese garden" \
  --model <model-id> \
  --param aspect_ratio=16:9 \
  -o garden.png

# Check image-to-image parameters
anycap image models <model-id> schema --operation generate --mode image-to-image

# Transform an image (image-to-image)
anycap image generate \
  --prompt "make it look like an oil painting" \
  --model <model-id> \
  --mode image-to-image \
  --param images=./garden.png \
  -o garden-oil.png
```
