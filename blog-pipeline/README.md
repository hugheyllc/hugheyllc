# hugheyllc.com blog pipeline

A scheduled Claude task drafts one blog post every Monday, Wednesday and Friday morning, opens a pull request and notifies Joe. Nothing publishes until the PR is merged.

| File | What it does | Edit it when |
|------|--------------|--------------|
| `blog-prompt.md` | Step-by-step run instructions | You want every future run to change |
| `../BLOG_TOPIC_QUEUE.md` | Topics in priority order, Voice Rule | You want to add, drop or reorder topics |
| `hero-image.py` | Draws the dark and gold hero image for each post (no outside service) | You want a new image style |

Day to day: merge the PR to publish, close it to reject, or reply in the Claude task with changes.

Try the image maker locally: `pip install cairocffi numpy pillow`, then
`python3 blog-pipeline/hero-image.py my-slug "Post title" "tag one, tag two"`.
