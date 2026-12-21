---
name: python-code-notebook-creator
description: Create or revise Python code and matching Colab notebooks for lessons and homework. Use for new requests, existing .py files, or existing .ipynb files. Test the local .py before generating the notebook.
metadata:
  id: "c4d6b03d2cc9e6515c3c67afde875d2e"
---

# Python Code and Notebook Creator

Treat the local Python script as the source of truth. Build the Colab notebook from the tested script, changing the setup and data access needed for Colab.

## Find the Script and Notebook

Read the applicable project instructions and locate the pair before editing. A notebook folder can have any name and may be nested anywhere in the requested scope.

- Look for `<name>.ipynb` directly in the notebook folder and `Local/<name>.py` directly in its `Local` subfolder. Given a notebook path, look down into `Local`. Given a script in `Local`, look in its parent folder for the notebook. Given a folder or title, search within the requested scope for that layout. Follow the project naming rules for new files.
- Match the basenames exactly, then compare the notebook's Python code cells to the script sections in execution order. Check that they implement the same lesson, homework, or project and that the shared Python code and teaching comments agree. Allow only the Colab-specific setup and data-access differences described below. Treat similar names as leads and resolve any ambiguity before editing a candidate.
- If the notebook exists without a script, reconstruct its Python code and comments under the notebook folder's `Local` subfolder, creating it as needed. Preserve relevant narrative and exercises for notebook regeneration. If the script exists without a notebook, generate its matching notebook in the parent of `Local` after testing. When both exist, edit the script first and reconcile any notebook-only changes that belong in the shared code.
- Use an established nearby pair as a formatting reference when available. Review related slides, datasets, or archived materials when required by the project instructions.

## Write and Test the Local Python First

Start the script with a title comment on line one using the matching lesson, assignment, or project title.

1. Put all Python imports at the top of the script in a dedicated `# %% Cell 1 Import Tools` section immediately after the title comment. This section contains only imports, blank lines, and comments about those imports. Begin setup, configuration, data loading, function definitions, and other executable code in later sections. If the script needs no imports, start Cell 1 with the first task.
2. Split the rest of the script into ordered sections using `# %% Cell N` markers. Number the code cells with consecutive integers starting at 1. When inserting, removing, or moving a cell, renumber the affected markers and lesson references to match execution order. Use the same numbers in any notebook cell references. Each section becomes one code cell. Keep teaching comments with their code and represent needed notebook magics as comments in the script.
3. Resolve required datasets, archives, and supporting files from the local project. Use the actual paths, exact filenames, and appropriate loaders. Keep the script runnable with those local files and leave GitHub downloads to the notebook.
4. Check Python syntax and run the script with the project's Python environment and real local inputs. Exercise relevant cases, including supplied input for interactive examples, and verify the results. Fix failures and repeat the checks before writing or updating the notebook. If execution is blocked, report the missing prerequisite and leave conversion pending. Honor any explicit request to pause for review.

## Build and Validate the Colab Notebook

After the script passes, start the notebook with a Markdown title cell using the project's heading convention. If the project uses a course or project heading, put it on its own line above the matching lesson or assignment title.

1. Convert each `# %%` section into its own code cell. Keep the import-only section as the first Python code cell after the Markdown title. If an import requires installing a package in Colab, put the installation command in a separate, unnumbered Colab-only cell before Cell 1. Put other setup and magic commands after the import cell and before use. Omit the structural title comment and cell markers. Preserve Python code and teaching comments verbatim except where Colab needs different setup or data-loading code. Preserve relevant Markdown and exercises from an existing notebook and clear stale execution counts and outputs.
2. For each required file, use a published raw GitHub URL with the correct owner, repository, ref, path, and exact filename when available. Read files directly when supported by the loader, or download and extract archives in the Colab runtime before opening their contents. Put this setup where the corresponding local loading occurs so downstream code uses the same inputs. Keep the notebook runnable in sequence without a local checkout.
3. If the URL or repository is unavailable, the file is unpublished, or the user requests a template, use `https://raw.githubusercontent.com/EXAMPLE-USER/EXAMPLE-REPO/main/path/to/file-name.csv` with the actual filename and a comment explaining how to replace the placeholder. Use URLs only for assets the notebook needs.
4. Validate the notebook format and title. If the script or notebook imports modules, verify that all Python imports are in Cell 1 and that Cell 1 contains only imports and their comments. Confirm the script cell markers match the notebook code cells in order, excluding any Colab-only installation cell from the count, and check that lesson references point to the intended cells. Compare each corresponding pair in order, including code and comments, and confirm any differences are required for Colab setup or data loading. Verify published asset links and run the notebook top to bottom in a fresh Colab runtime when available. Report any placeholder URLs or Colab execution that could not be verified.
