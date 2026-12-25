import { getCollection, type CollectionEntry } from 'astro:content';
import type { Lang } from '../config/site';

export type PostEntry = CollectionEntry<'posts'>;

export interface SeriesContext {
  seriesName: string;
  posts: PostEntry[];
  currentIndex: number;
  prev: PostEntry | null;
  next: PostEntry | null;
}

const RAW_BASE = import.meta.env.BASE_URL || '/';

export function withBase(path: string): string {
  if (!path) return RAW_BASE;
  if (/^https?:\/\//i.test(path)) return path;
  const normalizedBase = RAW_BASE.endsWith('/') ? RAW_BASE : `${RAW_BASE}/`;
  const normalizedPath = path.startsWith('/') ? path.slice(1) : path;
  return `${normalizedBase}${normalizedPath}`;
}

export function getHomeUrl(lang: Lang, useRootForEn = false): string {
  if (lang === 'en' && useRootForEn) {
    return withBase('/');
  }
  return withBase(`/${lang}/`);
}

export function getPostUrl(post: Pick<PostEntry, 'data'>): string {
  return withBase(`/${post.data.lang}/posts/${post.data.slug}/`);
}

export function getPostPath(lang: Lang, slug: string): string {
  return `/${lang}/posts/${slug}/`;
}

export function toAbsoluteUrl(path: string, site: URL | string | undefined): string {
  const origin = site ? String(site).replace(/\/$/, '') : 'https://ethanreedlabs.github.io';
  const resolvedPath = withBase(path);
  return new URL(resolvedPath, `${origin}/`).toString();
}

export async function getPublishedPosts(): Promise<PostEntry[]> {
  try {
    const entries = await getCollection('posts', ({ data }) => !data.draft);
    return entries.sort(comparePostsForSeries);
  } catch {
    return [];
  }
}

export function comparePostsForSeries(a: PostEntry, b: PostEntry): number {
  const orderA = a.data.seriesOrder;
  const orderB = b.data.seriesOrder;
  if (orderA !== undefined && orderB !== undefined && orderA !== orderB) {
    return orderA - orderB;
  }
  if (orderA !== undefined && orderB === undefined) return -1;
  if (orderA === undefined && orderB !== undefined) return 1;
  return b.data.pubDate.getTime() - a.data.pubDate.getTime();
}

export async function getPostsByLang(lang: Lang): Promise<PostEntry[]> {
  const all = await getPublishedPosts();
  return all.filter((entry) => entry.data.lang === lang).sort(comparePostsForSeries);
}

export function findTranslation(
  allPosts: PostEntry[],
  currentPost: PostEntry,
  targetLang: Lang
): PostEntry | undefined {
  return allPosts.find(
    (candidate) =>
      candidate.data.lang === targetLang &&
      candidate.data.translationKey === currentPost.data.translationKey
  );
}

export function getSeriesContext(allLangPosts: PostEntry[], currentPost: PostEntry): SeriesContext | null {
  const seriesKey = currentPost.data.series;
  const peers = seriesKey
    ? allLangPosts.filter((p) => p.data.series === seriesKey)
    : allLangPosts.filter((p) => p.data.seriesOrder !== undefined);

  if (peers.length <= 1) return null;

  const sorted = [...peers].sort((a, b) => {
    const oa = a.data.seriesOrder ?? Number.MAX_SAFE_INTEGER;
    const ob = b.data.seriesOrder ?? Number.MAX_SAFE_INTEGER;
    if (oa !== ob) return oa - ob;
    return a.data.pubDate.getTime() - b.data.pubDate.getTime();
  });

  const currentIndex = sorted.findIndex((p) => p.data.slug === currentPost.data.slug);
  if (currentIndex === -1) return null;

  return {
    seriesName: seriesKey || 'Series',
    posts: sorted,
    currentIndex,
    prev: currentIndex > 0 ? sorted[currentIndex - 1] : null,
    next: currentIndex < sorted.length - 1 ? sorted[currentIndex + 1] : null,
  };
}

export function formatDate(date: Date, lang: Lang): string {
  const year = date.getUTCFullYear();
  const month = date.getUTCMonth() + 1;
  const day = date.getUTCDate();
  if (lang === 'zh') {
    return `${year} 年 ${month} 月 ${day} 日`;
  }
  const monthNames = [
    'Jan',
    'Feb',
    'Mar',
    'Apr',
    'May',
    'Jun',
    'Jul',
    'Aug',
    'Sep',
    'Oct',
    'Nov',
    'Dec',
  ];
  return `${monthNames[month - 1]} ${day}, ${year}`;
}

export function estimateReadingTime(post: PostEntry): number {
  if (post.data.readingTimeMinutes && post.data.readingTimeMinutes > 0) {
    return post.data.readingTimeMinutes;
  }
  const body = post.body || '';
  if (post.data.lang === 'zh') {
    const cjkChars = (body.match(/[\u4e00-\u9fff]/g) || []).length;
    return Math.max(1, Math.ceil(cjkChars / 420));
  }
  const words = body.trim().split(/\s+/).filter(Boolean).length;
  return Math.max(1, Math.ceil(words / 230));
}
