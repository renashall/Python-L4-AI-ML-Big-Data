---
name: export-course-outline
description: Export this repository's Materials/Course Outline.md to Materials/Course Outline.docx using the supplied Word layout. Use when generating, refreshing, or reviewing a Word export of the course outline.
metadata:
  id: "0c70e95637ed0c0efe6c1161ab3075d0"
---

# Export the Course Outline

Use `Materials/Course Outline.md` as the source for the title, introduction, information, index, and lessons. The [Word template](references/templates/course-outline.docx) supplies the fonts, styles, page layout, index field, and page-number header.

Run the [exporter](scripts/export/export-course-outline.py) with Python 3.10 or later. It uses the Python standard library. Run the command below from the repository root.

```sh
python .agents/skills/export-course-outline/scripts/export/export-course-outline.py
```

The default output is `Materials/Course Outline.docx`. For a preview, use `--output "<preview path>.docx"`. Use `--source` to export another revision of the Markdown. The outline format is an H1 title, a bold subtitle, an introductory paragraph, an optional H2 Information section, an H2 index with links in lesson order, and H2 lessons with a summary, a bold task bullet, and an indented description bullet. The Information section supports bold labels, paragraphs, and bullets with inline HTTPS links. Older outlines may use the H2 Requirements heading. Keep each paragraph or bullet on one source line. The exporter reports invalid structure before writing.

If the document content changed, open the export in Word when available. If prompted, allow the index to update, or select **Update Table → Update entire table**. Verify the page references and lesson breaks after Word paginates the new content. Save the refreshed index when the requested output needs current cached page numbers. Report if the rendered pagination could not be checked.
