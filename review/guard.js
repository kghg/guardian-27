// SPDX-License-Identifier: AGPL-3.0-only
// Isolated-world, post-navigation check. Never export the URL or query.
(() => {
  function inspect() {
    const params = new URL(location.href).searchParams;
    for (const name of ['q','query','search','search_query','text']) {
      for (const value of params.getAll(name)) {
        if (classify(value) === 'block') {
          window.stop();
          location.replace('about:blank');
          return;
        }
      }
    }
  }
  inspect();
  addEventListener('pageshow', inspect);
  addEventListener('popstate', inspect);
})();
