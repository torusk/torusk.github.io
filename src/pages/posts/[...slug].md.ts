import { getCollection } from 'astro:content';
import type { APIRoute } from 'astro';
import { SITE } from '../../consts';

export async function getStaticPaths() {
  const posts = (await getCollection('posts')).filter((p) => !p.data.draft);
  return posts.map((post) => ({
    params: { slug: post.id },
    props: { post },
  }));
}

export const GET: APIRoute = async ({ props }) => {
  const { post } = props as { post: Awaited<ReturnType<typeof getCollection>>[number] };
  const header = [
    `# ${post.data.title}`,
    '',
    `- URL: ${SITE.url}/posts/${post.id}/`,
    `- Published: ${post.data.pubDate}`,
    ...(post.data.updatedDate ? [`- Updated: ${post.data.updatedDate}`] : []),
    ...(post.data.categories.length ? [`- Categories: ${post.data.categories.join(', ')}`] : []),
    ...(post.data.tags.length ? [`- Tags: ${post.data.tags.join(', ')}`] : []),
    '',
    '---',
    '',
  ].join('\n');

  return new Response(header + (post.body || '').trim() + '\n', {
    headers: {
      'Content-Type': 'text/markdown; charset=utf-8',
    },
  });
};
