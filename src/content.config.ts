import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const posts = defineCollection({
  loader: glob({
    pattern: '**/*.md',
    base: './src/content/posts',
    generateId: ({ entry }) => entry.replace(/\\/g, '/').replace(/\.md$/i, ''),
  }),
  schema: z.object({
    title: z.string(),
    subtitle: z.string().default(''),
    description: z.string(),
    lang: z.enum(['en', 'zh']),
    slug: z.string(),
    translationKey: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    series: z.string().optional(),
    seriesOrder: z.number().int().positive().optional(),
    tags: z.array(z.string()).default([]),
    author: z.string().default('EthanReedLabs'),
    readingTimeMinutes: z.number().int().positive().optional(),
    draft: z.boolean().default(false),
    heroImage: z.string().optional(),
  }),
});

export const collections = { posts };
