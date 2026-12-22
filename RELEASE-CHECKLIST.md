# Release checklist

Every release goes through these steps, in this order. Steps 1 to 4 come before the files are built for publication; a release that fails any step is not published.

A figure can be computed without error, and rebuild byte for byte, and still not be what its label, its source or the standard says it is. The steps below test that first, and the arithmetic second.

## 1. Definitions, before any code

For each new or changed column, write its row in `DEFINITIONS.md` first:

- Open the standard the column serves (GHG Protocol Scope 2 Guidance, Scope 3 Technical Guidance) and copy the formula or boundary statement it gives. Does the column compute that, all of it?
- Open the source's own definition of each input (the indicator note, the methodology page, the column description). What is the denominator? What year? What does it include that the label does not say?
- Write down any gap between the definition and what will be published under "Known gaps".

Read the documents themselves on the day. Do not work from memory or from an earlier summary.

## 2. One release, not several

Collect the changes for a release and publish them together. Leave at least one day between finishing the build and publishing it, and read the README from the top on the second day.

## 3. Automatic checks

```bash
python3 scripts/datapackage.py --check     # sizes, checksums and columns match the descriptor
python3 scripts/release_check.py           # factor, gas, upstream and loss columns recomputed from published columns; README figures that come from the data recomputed
python3 scripts/test_release_check.py      # the checks still catch each past mistake when it is planted
```

All three run on every push. When a reviewer or user reports something the checks did not catch, plant it in `test_release_check.py` first, extend `release_check.py` until it is caught, and then fix it.

A new figure in the README that comes from the data files needs a line in `release_check.py` that recomputes it. A figure quoted from an input is checked by hand against the input and listed in step 4.

## 4. What has been said elsewhere

List every statement made about this dataset outside the repository since the last release: the method page, the Kaggle description, replies to reviewers and users. For each one, find the column or sentence in this release that makes it true. A statement with nothing behind it is either fixed in this release or corrected with the person it was made to.

## 5. Rebuild from a clean clone

Clone the tag into an empty folder, point `GRIDOP_RAW` at the downloads listed in `inputs/sources.json`, run the build, and compare with the committed files byte for byte.

## 6. Reviewer preview

Before a version gets a DOI, send reviewers the release branch or a draft archive and give them time to answer. A DOI is permanent; a branch is not.

## 7. Publish

1. Reserve the version DOI on Zenodo. Put it in the README ("Version x.y.z is ...") and in `CITATION.cff`, and set the release date in both.
2. `python3 scripts/release_check.py --publish`
3. Tag, push, upload the files, publish the Zenodo version.

## 8. Test the download as a user

Download the published files into an empty folder and run:

```bash
python3 scripts/release_check.py --package path/to/download
```

It checks the sizes and checksums of what was downloaded, recomputes every formula from those files, and works four cases by hand: Spain, the largest net importer, the largest net exporter and a country with no loss figure. Do the same for the Kaggle copy.

## 9. Everything that repeats the figures

The method page and its lookup, the GreenCalculus API, the Kaggle dataset, its column descriptions and the notebook all restate this dataset. Update each one and check that it shows the new version.
