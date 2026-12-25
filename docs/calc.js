(function(){
  var box = document.getElementById('calc'), p = document.getElementById('price');
  if(!box || !p) return;
  function won(n){return Number(n).toLocaleString('ko-KR') + '원'}
  function terms(){
    var r = document.querySelector('input[name=tier]:checked');
    return r && r.value === 'v' ? {rate:+box.dataset.vrate, cap:+box.dataset.vcap} : {rate:+box.dataset.rate, cap:+box.dataset.cap};
  }
  function run(){
    var t = terms(), price = Number(p.value), est = price > 0 ? Math.min(Math.floor(price * t.rate / 100), t.cap) : 0;
    document.getElementById('get').textContent = won(est);
    document.getElementById('pay').textContent = won(Math.max(price - est, 0));
    var a = document.getElementById('f-rate'), b = document.getElementById('f-cap');
    if(a) a.textContent = '구매 금액의 ' + t.rate + '%';
    if(b) b.textContent = won(t.cap);
  }
  p.addEventListener('input', run);
  document.addEventListener('change', function(ev){ if(ev.target.name === 'tier') run(); });
  run();
})();
