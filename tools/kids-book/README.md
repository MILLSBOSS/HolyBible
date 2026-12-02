# Kids storybook generator

Builds `print/My_Bible_Storybook_Coloring_Book.pdf`: 30 Bible stories retold for children, each with an original picture to color.

```
pip install reportlab
cd tools/kids-book && python3 build_book.py
```

- `stories.py`: story text, Bible references and talk-about-it questions
- `scenes.py`: one drawing per story (built from shapes in `draw.py`)
- Fonts: Andika (SIL OFL) and Chewy (Apache 2.0); licenses are in `fonts/`.
