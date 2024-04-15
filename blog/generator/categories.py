import json
from . import openai

MODEL = "gpt-4-turbo"


def build_category_tree(categories, parent=None, level=0):
    tree_string = ""
    indent = " " * (
        level * 2
    )  # Ajusta la cantidad de espacios según el nivel para la indentación

    # Filtra las categorías por el padre actual
    children = filter(lambda x: x.parent == parent, categories)

    for child in children:
        # Agrega el nombre de la categoría actual al string, con la indentación correspondiente
        tree_string += f"{indent}- {child.name}\n"
        # Llamada recursiva para agregar las subcategorías, aumentando el nivel
        tree_string += build_category_tree(categories, parent=child, level=level + 1)

    return tree_string


def generate_categories(categories, blog, batch_size=1):
    categories_tree = build_category_tree(categories)

    prompt = f"""
You're a journalist for a blog that create new categories for its posts. The blog has the following categories:
{categories_tree}
The blog description is: {blog.description}
The blog domain is: {blog.domain}
Please poblate fisrt categories related to current categories, and configure the parent category for each one.
Please don't generate categories that already exist.
Please generate {batch_size} new categories for this blog. Answer using the following JSON format:
[
{{
    "name": "Category name",
    "description": "Category description",
    "parent": "Parent category name"
}}
]
Please be original and creative with the new categories you generate. Try to make them relevant to the existing categories and the blog's theme.

Create categories related to different countries, cities, continents, or regions, and ensure they are distinct from the existing categories.
    """

    prompt = prompt.strip()

    print(prompt)

    response = openai.chat.completions.create(
        model=MODEL, messages=[{"role": "system", "content": prompt}]
    )

    response = response.choices[0].message.content

    if "```json" in response:
        response = response.split("```json")[1].strip()
        response = response.split("```")[0].strip()

    return json.loads(response)
