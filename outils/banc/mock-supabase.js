/* Faux client Supabase pour le banc de test : données en mémoire (window.__DB), session simulée */
(() => {
  let saved = null; try { saved = JSON.parse(sessionStorage.getItem('__DB') || 'null'); } catch (e) {}
  const DB = window.__DB = new Map(Object.entries(saved || window.__SEED || {}));
  const persist = () => { try { sessionStorage.setItem('__DB', JSON.stringify(Object.fromEntries(DB))); } catch (e) {} };
  const listeners = []; let session = window.__SESSION === false ? null : { user: { id: 'u1', email: 'thomas@test.fr' }, access_token: 't' };
  const authCbs = [];
  const q = (table) => {
    const st = { op: 'select', filters: [], cols: '*' };
    const api = {
      select(c) { st.cols = c; return api; },
      range(a, b) { st.range = [a, b]; return api.then ? api : api; },
      eq(k, v) { st.filters.push([k, v]); return api; },
      maybeSingle() { st.single = true; return api; },
      upsert(row) { st.op = 'upsert'; st.row = row; return api; },
      delete() { st.op = 'delete'; return api; },
      then(res, rej) {
        try {
          if (window.__FAIL) return res({ data: null, error: { message: 'panne simulée' } });
          if (st.op === 'upsert') { const old = DB.get(st.row.path); DB.set(st.row.path, JSON.parse(JSON.stringify(st.row.data))); persist(); listeners.forEach(f => f({ eventType: old ? 'UPDATE' : 'INSERT', new: { path: st.row.path, data: st.row.data } })); return res({ data: null, error: null }); }
          if (st.op === 'delete') { const p = (st.filters.find(f => f[0] === 'path') || [])[1]; DB.delete(p); persist(); return res({ data: null, error: null }); }
          let rows = [...DB.entries()].map(([path, data]) => ({ path, data: JSON.parse(JSON.stringify(data)) }));
          st.filters.forEach(([k, v]) => { rows = rows.filter(r => r[k] === v); });
          if (st.single) return res({ data: rows[0] ? { data: rows[0].data } : null, error: null });
          if (st.range) rows = rows.slice(st.range[0], st.range[1] + 1);
          return res({ data: rows, error: null });
        } catch (e) { rej && rej(e); }
      }
    };
    return api;
  };
  window.supabase = { createClient: () => ({
    from: q,
    channel: () => { const ch = { on: (a, b, f) => { listeners.push(f); return ch; }, subscribe: () => ch }; return ch; },
    auth: {
      getSession: async () => ({ data: { session } }),
      signInWithPassword: async ({ email, password }) => { if (password !== 'bon') return { error: { message: 'x' } }; session = { user: { email } }; authCbs.forEach(f => f('SIGNED_IN', session)); return { data: { session }, error: null }; },
      resetPasswordForEmail: async () => ({}), updateUser: async () => ({}),
      signOut: async () => { session = null; authCbs.forEach(f => f('SIGNED_OUT', null)); return {}; },
      onAuthStateChange: f => { authCbs.push(f); return { data: { subscription: { unsubscribe() {} } } }; }
    }
  }) };
})();
