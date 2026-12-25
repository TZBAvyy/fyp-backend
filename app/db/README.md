# Database Documentation

- All ids are random UUIDs, and all times are in UTC.
- Lengths are in centimetres. A flat width ends in `_cm`, a full circumference in `_circ_cm`.


## `status` Enum

| Status | Meaning |
|---|---|
| `pending` | Not processed |
| `in_progress` | Still being read |
| `failed` | Extraction went wrong; the reason is in the linked job |
| `completed` | Ready to use in fits |

Manual input start as `completed`. The others start as `pending`.

## `garments`

Each row is one garment listing.

| Column | What it holds |
|---|---|
| `id` | Identifies the listing |
| `origin` | How it was added: `url`, `screenshot` or `manual` |
| `garment_type` | `tshirt` is the only type that can be fitted. Empty if not known yet |
| `name` | Product name. Optional |
| `sizes` | JSON with the garment's measurements for each size. **Fits are built from this** |
| `fabric` | JSON with the material percentages and stretch |
| `tables` | JSON with the size charts as found on the page or image. Empty for manual entry |
| `status` | Where the listing is in the process (see below) |
| `created_at` | When it was added |

### `sizes`

Size, then measurement, then the value and where it came from:

```json
{"M": {"pit_to_pit_cm": {"value": 52.07, "source": "listing", "confidence": 0.9,
                         "original_value": 20.5, "original_unit": "in"}}}
```

- `source` is `listing` if it was extracted, or `user` if someone typed or corrected it.
- `original_value` and `original_unit` keep what the shop printed.

### `fabric`

```json
{"composition": {"cotton": 95, "elastane": 5}, "stretch_percent": null}
```

### `tables`

A list of charts, kept so the user can compare them with the extracted values. Each has `kind` (such as a garment chart or a
body chart), `source` (`html`, `image` or `text`), `unit`, `title`, `columns` and `rows`.

---

## `bodies`

Each row is one person's mannequin: a preset plus any measurements they entered.

| Column | What it holds |
|---|---|
| `id` | Identifies the body |
| `preset_id` | The starting mannequin, such as `neutral_average` |
| `measurements` | JSON with the measurements **asked for**. Ease is calculated from these |
| `achieved` | JSON with what the 3D mannequin **actually** measures. Empty until a real drape finishes |
| `created_at` | When it was added |

### `measurements`

Always holds all six values: `height_cm`, `chest_circ_cm`, `waist_circ_cm`, `hips_circ_cm`, `shoulder_width_cm` and
`arm_length_cm`. Anything the user leaves out comes from the preset:

```json
{"chest_circ_cm": {"value": 97.0, "source": "user", "confidence": 1.0},
 "waist_circ_cm": {"value": 85.1, "source": "template_default", "confidence": 0.4}, "…": "…"}
```

- `source` is `user` if they entered it, or `template_default` if it came from the preset.
- `confidence` is 1.0 for entered values and 0.4 for preset ones.

### `achieved`

Plain numbers, without source or confidence:

```json
{"height_cm": 172.0, "chest_circ_cm": 97.0, "waist_circ_cm": 85.1, "…": "…"}
```

The worker reshapes a 3D body to match the request, and the match can be very slightly off. The largest difference in the
evaluation was 0.09 cm. The fake drape worker never fills this in.

### Good to know

- **No `status` or `job_id`:** creating a body is instant. The mannequin is built during a drape.
- **Can't be edited:** changing a measurement means creating a new body.
- **Limits are checked first:** a value outside the preset's range is rejected and nothing is saved.
- **Presets aren't in the database:** they are in `packages/fitcore/fitcore/config/body_presets.json`.
- **This is personal data:** there is no name or account, but anyone who has the `id` can read or delete the row. Drapes also
  save a copy of the measurements in file storage.

---

## `fits`

Each row is one size of one listing compared with one body.

| Column | What it holds |
|---|---|
| `id` | Identifies the fit |
| `listing_id` | The garment, in `listings` |
| `body_id` | The person, in `bodies` |
| `size` | The size being tried, such as `M`. It must be one of the listing's sizes |
| `ease` | JSON with how tight or loose each region is. Calculated when the fit is created |
| `job_id` | Link to the 3D drape in `jobs`. Several fits can share one |
| `created_at` | When it was created |

### `ease`

```json
{"regions": {
   "chest": {"label": "fitted", "garment_circ_cm": 104.0, "body_circ_cm": 97.0, "ease_cm": 7.0,
             "required_stretch": 0.0, "confidence": 1.0, "uses_template_default": false},
   "shoulder": {"label": "fitted", "garment_cm": 45.0, "body_cm": 42.6, "difference_cm": 2.4,
                "confidence": 0.4, "uses_template_default": true}, "…": "…"},
 "stretch_percent": 10.0, "stretch_source": "template_default", "thresholds_status": "provisional"}
```

- **Regions:** `chest`, `waist`, `hips`, `shoulder` and `sleeve`.
- **`label`:** `too_tight`, `tight`, `fitted`, `relaxed`, `loose` or `no_data`.
- **`ease_cm`:** garment minus body. Negative means the garment is smaller than the body.
- **`required_stretch`:** how far the fabric must stretch to go around the body; 0.045 means 4.5%.
- **`uses_template_default`:** `true` if a guessed value was used, so the result is less certain.
- **`thresholds_status`:** `provisional`, because the label limits are guesses that haven't been checked against real people.

### Not stored here

- **The drape result:** region scores, 3D meshes and heatmap data are in file storage. The API finds them through `job_id`.
- **The drape's status:** it is in the linked `jobs` row (`queued`, `running`, `succeeded` or `failed`).

### Good to know

- **Ease doesn't need the drape:** it is saved at once and stays valid if the drape fails.
- **Fits are snapshots:** editing the listing later doesn't change fits that already exist. Create a new fit instead.
- **Identical drapes are shared:** the same garment, body and fabric reuse a finished or running drape. Its files are deleted
  only when the last fit that uses them is deleted.
