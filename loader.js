// 与 pages18.py 的 GLB 重排一一对应。只分配一个完整模型缓冲区。
function restoreCampus(buffer) {
  const size = new DataView(buffer).getUint32(12, true);
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, size)));
  let scratch = new Uint8Array(0);
  for (const accessor of doc.accessors) {
    const view = doc.bufferViews[accessor.bufferView];
    const bytes = new Uint8Array(buffer, 28 + size + view.byteOffset, view.byteLength);
    const count = accessor.count, stride = bytes.length / count;
    if (scratch.length < bytes.length) scratch = new Uint8Array(bytes.length);
    scratch.set(bytes);
    for (let column = 0; column < stride; ++column) {
      let p = column * count;
      for (let i = column; i < bytes.length; i += stride) bytes[i] = scratch[p++];
    }
    if (accessor.componentType === 5125) {
      const indices = new Uint32Array(buffer, bytes.byteOffset, count);
      for (let i = 1; i < count; i++) indices[i] += indices[i - 1];
    }
  }
}

async function loadCampus(info) {
  if (!window.DecompressionStream || !window.WebGLRenderingContext ||
      !document.createElement('canvas').getContext('webgl2')) {
    throw new Error('graphics');
  }
  const progress = document.querySelector('#loading progress');
  const phase = document.querySelector('#phase');
  const total = info.parts.reduce((sum, part) => sum + part[1], 0);
  const buffer = new ArrayBuffer(info.size);
  const target = new Uint8Array(buffer);
  let next = 0, done = 0, stopped = false;
  const mb = n => (n / 1e6).toFixed(1);
  function update() {
    progress.value = 94 * done / total;
    phase.textContent = '正在载入校园　' + mb(done) + ' / ' + mb(total) + ' MB';
  }
  async function worker() {
    while (next < info.parts.length && !stopped) {
      const [path, length, offset] = info.parts[next++];
      const end = Math.min(offset + info.step, info.size);
      for (let attempt = 0; attempt < 3 && !stopped; attempt++) {
        let pos = offset, received = 0;
        const controller = new AbortController();
        let timer;
        function keepAlive() {
          clearTimeout(timer);
          timer = setTimeout(() => controller.abort(), 45000);
        }
        try {
          keepAlive();
          const res = await fetch(path, {signal: controller.signal, cache: attempt ? 'reload' : 'default'});
          if (!res.ok) throw new Error(path + ' ' + res.status);
          const meter = new TransformStream({transform(chunk, stream) {
            keepAlive();
            done += chunk.length;
            received += chunk.length;
            if (!stopped) update();
            stream.enqueue(chunk);
          }});
          const reader = res.body.pipeThrough(meter).pipeThrough(new DecompressionStream('gzip')).getReader();
          while (true) {
            const result = await reader.read();
            if (result.done) break;
            if (pos + result.value.length > end) throw new Error('Chunk overflow');
            target.set(result.value, pos);
            pos += result.value.length;
          }
          if (pos !== end || received !== length) throw new Error('Incomplete chunk');
          break;
        } catch (error) {
          controller.abort();
          done -= received;
          if (attempt === 2) { stopped = true; throw error; }
          await new Promise(resolve => setTimeout(resolve, 900 * (attempt + 1)));
        } finally {
          clearTimeout(timer);
        }
      }
    }
  }
  update();
  await Promise.all([worker(), worker(), worker()]);
  progress.value = 97;
  phase.textContent = '正在准备建筑、树木和光影…';
  await new Promise(resolve => setTimeout(resolve, 40));
  restoreCampus(buffer);
  return buffer;
}

function campusError(error) {
  console.error(error);
  const phase = document.getElementById('phase');
  if (!phase) return;
  phase.textContent = error.message === 'graphics'
    ? '请开启硬件加速并使用新版浏览器，或直接观看影片。'
    : '校园加载失败，请检查网络后重试，或直接观看影片。';
  document.querySelector('#loading progress').hidden = true;
  document.getElementById('retry').hidden = false;
}
