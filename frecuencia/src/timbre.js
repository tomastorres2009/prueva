const d = new URLSearchParams(location.search), $ = i => document.getElementById(i), n = d.get('nombre') || 'Alguien';
$('n').textContent = n; $('f').textContent = [...n.trim()][0]?.toUpperCase() || '?'; $('q').textContent = (d.get('video') ? 'Videollamada' : 'Llamada') + (d.get('grupo') ? ' de grupo' : ' entrante');
$('si').onclick = () => pc.toca('responder'); $('no').onclick = () => pc.toca('rechazar');
