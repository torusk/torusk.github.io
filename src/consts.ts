export const SITE = {
  title: 'Torus Lab',
  subtitle: '言語とAIとお金の実験室',
  description:
    'Web3・生成AI・語学（英語/中国語）・ガジェット・資産運用の一次情報ログ。人間にもAIエージェントにも読みやすい知識ベース。',
  url: 'https://torusk.github.io',
  author: 'toru',
  navCategories: [
    'AI関係',
    '楽天経済圏',
    '英語学習',
    '中国語学習',
    'Apple製品',
    'ブロックチェーン',
  ],
  social: {
    x: '',
    github: '',
    youtube: '',
  },
};

export function categorySlug(name: string): string {
  return encodeURIComponent(name);
}

export function formatDate(dateStr: string): string {
  if (!dateStr) return '';
  return dateStr.replace(/-/g, '.');
}

/**
 * 右サイドバー「人気記事」ランキング（最大8件）。
 * 上から 1位〜8位 の順に表示されます。順位を変えたいときはこの配列を並べ替えてください。
 */
export const POPULAR_SLUGS: string[] = [
  'start-study-chinese',
  'tailscale-termius-setting',
  'logicool-trackball-repair-with-chatgpt',
  'agentkit-hat-without-claude-code',
  'alibaba-cloud-qwen-setting',
  'en-rarejop1',
  'ipad-setting1',
  'en-rarejob2',
];
