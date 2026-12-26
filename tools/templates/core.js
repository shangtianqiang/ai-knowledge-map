/* 学习进度：只存在读者自己的浏览器里 */
var AKM = (function(){
  var K = 'akm.v1';
  function read(){
    try { var s = JSON.parse(localStorage.getItem(K)); if (s && s.done) return s; } catch(e){}
    return { done:{}, quiz:{}, last:null };
  }
  var S = read();
  function write(){ try { localStorage.setItem(K, JSON.stringify(S)); } catch(e){} }
  window.addEventListener('storage', function(e){ if (e.key === K){ S = read(); document.dispatchEvent(new Event('akm')); } });
  window.addEventListener('pageshow', function(e){ if (e.persisted){ S = read(); document.dispatchEvent(new Event('akm')); } });
  return {
    done: function(id){ return !!S.done[id]; },
    set: function(id, on){ S = read(); if (on) S.done[id] = 1; else delete S.done[id]; write(); document.dispatchEvent(new Event('akm')); },
    visit: function(id){ S = read(); S.last = id; write(); },
    last: function(){ return S.last; },
    quiz: function(i){ return S.quiz[i]; },
    setQuiz: function(i, n){ S = read(); if (!(S.quiz[i] >= n)) S.quiz[i] = n; write(); },
    clear: function(){ S = { done:{}, quiz:{}, last:null }; write(); document.dispatchEvent(new Event('akm')); }
  };
})();
