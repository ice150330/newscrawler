import { useStatsStore } from './stats';
import { useArticleStore } from './article';
import { useSpiderStore } from './spider';

/**
 * 根状态管理
 * 统一初始化所有 store，提供全局状态管理能力
 * @returns 所有 store 实例和初始化函数
 */
export function useRootStore() {
  const stats = useStatsStore();
  const article = useArticleStore();
  const spider = useSpiderStore();

  /**
   * 初始化所有 store
   * 并行获取所有必要数据
   */
  async function init() {
    await Promise.all([
      stats.fetchStats(),
      spider.fetchSpiders()
    ]);
  }

  return {
    stats,
    article,
    spider,
    init
  };
}
