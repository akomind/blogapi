import json
from . import openai
from .categories import build_category_tree

MODEL_FOR_INIT = "gpt-4-turbo"
MODEL_FOR_POSTS = "gpt-4-turbo"


def build_post_list(posts):
    post_list = ""
    for post in posts:
        post_list += f"- {post['title']} by {post['author']} in {post['categories']}\n"
    return post_list


def generate_init_data(post_list, author, categories_tree, batch_size=1):
    prompt = f"""
As a journalist for a blog, your task is to generate new post titles and descriptions that align with the blog's themes and categories. Here are the details you need to consider:

- Blog Categories: {categories_tree}
- Existing Posts: {post_list}
- Journalist Information:
  - Name: {author.name}
  - Bio: {author.bio}

Keep in mind to follow SEO best practices while crafting the titles and descriptions.

You will need to provide the output in JSON format. Each entry in the array should adhere to the following structure:

[
    {{
        "title": "A captivating title that fits within the blog's themes",
        "description": "A concise yet enticing description of the post's content, incorporating SEO keywords effectively.",
        "categories": ["Relevant", "Category", "Names"],
        "featured_image_description": "Provide a detailed description for a hyper-realistic image that would accompany the post, ensuring it fits the requirements of a 1024x1024 pixel resolution, with natural lighting, accurate shadows, rich textures, and true-to-life colors, as if taken by a professional camera under ideal conditions."
    }}
    // Repeat structure for each new post
]

Ensure that the language and style of the titles and descriptions are consistent with the author's bio and the overall tone of the blog.

Create a guide of what to do in 5-10-15 days in a city you have never visited before. The guide should include a mix of tourist attractions, local cuisine, and hidden gems that are off the beaten path. The guide should be informative, engaging, and tailored to a diverse audience.

Generate {batch_size} new posts for the blog, ensuring variety and relevance to the categories provided.
   """

    prompt = prompt.strip()

    response = openai.chat.completions.create(
        model=MODEL_FOR_INIT,
        messages=[{"role": "system", "content": prompt}],
        temperature=0.8,
    )

    response = response.choices[0].message.content

    if "```json" in response:
        response = response.split("```json")[1].strip()
        response = response.split("```")[0].strip()

    return json.loads(response)


def generate_supervised_post(author, post, body):
    prompt = f"""
    You are a supervisor tasked with reviewing a blog post written by a journalist. Below are the details of the post:

    - Title: {post['title']}
- Categories: {', '.join(post['categories'])}
- Author Information:
  - Name: {author.name}
  - Bio: {author.bio}
  - Blog Description: {author.blog.description}
- Post Details:
  - Description: {post['description']}
  - Word Count: Minimum 10000 words
  - SEO: Please adhere to SEO best practices
  - Tone: Friendly, engaging, informative, and helpful
  - Structure: Well-organized and reader-friendly
  - Body:
{body}

Do not repeat the title, categories, author information, or blog description within the body of the post.

For visual enhancement, include at least one image description using the following format:
<ia-image>Description of a hyper-realistic image that emulates a high-resolution photograph, with dimensions of 1024x1024 pixels, showcasing natural lighting, accurate shadows, rich textures, and true-to-life colors.</ia-image>

Your response should be formatted in HTML. Apply TailwindCSS classes for styling. Use text formatting, such as bold and italic, to enhance readability where appropriate.

Please improve the post including more details, fix any language issues, and ensure it meets the blog's standards, review every section and add more information to make it more engaging and informative.

Please answer in JSON format with the following structure:
    
    {{
        "body": "The improved blog post body in HTML format.",
        "changes": "A list of changes made to the original post."
    }}

Please begin with the HTML post content, excluding the body tag.
    """

    prompt = prompt.strip()

    response = openai.chat.completions.create(
        model=MODEL_FOR_POSTS,
        messages=[{"role": "system", "content": prompt}],
        temperature=0.8,
    )

    response = response.choices[0].message.content

    if "```html" in response:
        response = response.split("```html")[1].strip()
        response = response.split("```")[0].strip()

    if "```json" in response:
        response = response.split("```json")[1].strip()
        response = response.split("```")[0].strip()

    # parse JSON
    response = json.loads(response)

    print(response["changes"])

    return response["body"]


def generate_posts(posts, author, categories, batch_size=1):
    categories_tree = build_category_tree(categories)
    post_list = build_post_list(posts)

    posts_to_be_generated = generate_init_data(
        post_list, author, categories_tree, batch_size
    )

    posts = []
    for post in posts_to_be_generated:
        print(f"Generating post: {post['title']}")
        prompt = f"""
You are tasked with composing a blog post for a content platform. Below are the details you'll need to craft the article:

- Title: {post['title']}
- Categories: {', '.join(post['categories'])}
- Author Information:
  - Name: {author.name}
  - Bio: {author.bio}
  - Blog Description: {author.blog.description}
- Post Details:
  - Description: {post['description']}
  - Word Count: Minimum 10000 words
  - SEO: Please adhere to SEO best practices
  - Tone: Friendly, engaging, informative, and helpful
  - Structure: Well-organized and reader-friendly

Do not repeat the title, categories, author information, or blog description within the body of the post.

For visual enhancement, include at least one image description using the following format:
<ia-image>Description of a hyper-realistic image that emulates a high-resolution photograph, with dimensions of 1024x1024 pixels, showcasing natural lighting, accurate shadows, rich textures, and true-to-life colors.</ia-image>

Your response should be formatted in HTML. Apply TailwindCSS classes for styling. Use text formatting, such as bold and italic, to enhance readability where appropriate.

Please begin with the HTML post content, excluding the body tag.
      """

        prompt = prompt.strip()

        response = openai.chat.completions.create(
            model=MODEL_FOR_POSTS,
            messages=[{"role": "system", "content": prompt}],
            temperature=0.8,
        )

        response = response.choices[0].message.content

        if "```html" in response:
            response = response.split("```html")[1].strip()
            response = response.split("```")[0].strip()

        response = generate_supervised_post(author, post, response)

        posts += [
            {
                "title": post["title"],
                "body": response,
                "description": post["description"],
                "author": author,
                "categories": post["categories"],
                "featured_image_description": post["featured_image_description"],
            }
        ]

    return posts
