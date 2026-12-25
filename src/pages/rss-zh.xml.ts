import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { SITE_META, SITE_URL } from '../config/site';
import { getPostUrl, getPostsByLang } from '../lib/posts';

export async function GET(context: APIContext) {
  const posts = await getPostsByLang('zh');
  const meta = SITE_META.zh;

  return rss({
    title: meta.rssTitle,
    description: meta.rssDescription,
    site: context.site ?? SITE_URL,
    customData: '<language>zh-cn</language>',
    items: posts.map((post) => ({
      title: post.data.title,
      description: post.data.description,
      pubDate: post.data.pubDate,
      link: getPostUrl(post),
      categories: post.data.tags,
      author: post.data.author,
    })),
  });
}
