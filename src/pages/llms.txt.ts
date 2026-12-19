import { getCollection } from 'astro:content';
import type { APIRoute } from 'astro';
import { SITE } from '../consts';

export const GET: APIRoute = async () => {
  const posts = (await getCollection('posts'))
    .filter((p) => !p.data.draft)
    .sort((a, b) => b.data.pubDate.localeCompare(a.data.pubDate));

  const lines: string[] = [
    `# ${SITE.title} — ${SITE.subtitle}`,
    '',
    `> ${SITE.description}`,
    '',
    `Site: ${SITE.url}`,
    `Total Posts: ${posts.length}`,
    '',
    'Each article has a clean Markdown representation at `/posts/<slug>.md` for direct LLM/agent consumption.',
    '',
    '## Posts',
    '',
  ];

  for (const post of posts) {
    const cats = post.data.categories.join(', ');
    const desc = post.data.description ? ` — ${post.data.description}` : '';
    lines.push(
      `- [${post.data.title}](${SITE.url}/posts/${post.id}.md) (${post.data.pubDate}${cats ? ` | ${cats}` : ''})${desc}`,
    );
  }

  return new Response(lines.join('\n') + '\n', {
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
    },
  });
};
