# Yesterday 2112 · Jane Eyre cut

A silent, bilingual three-shot study within a Traditional Chinese music storybook.
The reference is Charlotte Brontë, *Jane Eyre* (1847), chapter XXVII.
The dialogue is original. The same question changes meaning across the cut.

| Story scene | Feature | Reel | Motif |
|---|---|---|---|
| 39 | 38:00 | 00:00 | Jane leaves. Does love entail staying? |
| 68 | 67:00 | 00:12 | The bookmark turns. Does listening confer consent to publish? |
| 76 | 75:00 | 00:24 | A stripe of light crosses a chair. Does patriotism entail hatred? |

The scene links capture editorial choices. Automated checks detect selected changes to text and timing. They cannot judge a translation or decide an ethical premise.

## Render
From cinema/feature on Ubuntu with Python 3.10+, ffmpeg with libx264, Pillow, NumPy,
fonts-dejavu-core and fonts-noto-cjk, run

    python3 -m unittest test_motif
    python3 deliver.py

Add --feature to the second command for the long cut. Allow several GB of working space. Run in a clean working copy because the process replaces local renders. The full score is synthesized even for the reel, to keep its three cues aligned. The feature retains continuous music. No dialogue recording, AI endpoint, uploaded source media, publication or scheduler is involved.

When this workflow is present on the default branch, choose Yesterday 2112 - Jane Eyre cut under Actions, then Run workflow. The feature switch defaults to off. Check your Actions allowance before running. The artifact expires after three days.

The reel contains 864 frames at 1080p24. The optional feature keeps the base storybook at 720p24, including its slower stepped animation. The inserts replace the first twelve seconds of each linked minute and are scaled down from 1080p. Other scenes retain their original pacing. Review the first subtitle reappearing on each return before a final edit. This is a working cut.

The output includes a shot index, stills and SHA-256 checksums. The verifier decodes the entire video, checks timing and formats, and compares nine frames inside the inserts plus three return frames against references. Run from the artifact directory to recheck file integrity:

    sha256sum -c SHA256SUMS
