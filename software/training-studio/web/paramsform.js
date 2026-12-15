import {html,useState,useEffect,useRef} from '/shared/vendor/preact-htm.module.js';
import {Icon,Badge} from './ui.js';
import {request} from './client.js';
import {formatNumber,normalizeOverrides} from './state.js';

function initialValues(schema, overrides) {
  const values = {};
  for (const group of schema?.groups || []) for (const param of group.params) {
    const saved = overrides && Object.hasOwn(overrides, param.key) ? overrides[param.key] : undefined;
    if (param.type === 'vector') values[param.key] = Array.isArray(saved) ? saved.join(',') : String(saved ?? (param.default || []).join(','));
    else if (param.type === 'range') values[param.key] = Array.isArray(saved) ? [...saved] : [...(param.default || [])];
    else values[param.key] = saved ?? param.default;
  }
  return values;
}

export function ParamsFields({recipeId, overrides, onChange}) {
  const [schema, setSchema] = useState(null);
  const [values, setValues] = useState({});
  const [errors, setErrors] = useState({});
  const saved = useRef(overrides);
  saved.current = overrides;

  useEffect(() => {
    let live = true;
    const controller = new AbortController();
    setSchema(null);
    request(`/api/schema?recipe=${encodeURIComponent(recipeId)}`, {signal: controller.signal})
      .then(data => {
        if (!live) return;
        setSchema(data);
        setValues(initialValues(data, saved.current));
        setErrors({});
      })
      .catch(() => { if (live) setSchema(null); });
    return () => { live = false; controller.abort(); };
  }, [recipeId]);

  if (!schema?.groups?.length) return null;
  const total = schema.groups.reduce((sum, group) => sum + group.params.length, 0);

  const change = (key, value) => {
    const updated = {...values, [key]: value};
    setValues(updated);
    const result = normalizeOverrides(schema, updated);
    setErrors(result.errors);
    onChange(result.overrides, Object.keys(result.errors).length > 0);
  };
  const reset = () => {
    setValues(initialValues(schema, null));
    setErrors({});
    onChange({}, false);
  };
  const control = param => {
    const value = values[param.key];
    const numeric = (current, update) => html`<input type="number" inputmode="decimal" value=${current} min=${param.min} max=${param.max} step="any" onInput=${e => update(e.target.value)}/>`;
    if (param.type === 'number') return numeric(value, next => change(param.key, next));
    if (param.type === 'range') return html`<div class="param-range">${numeric(value?.[0], next => change(param.key, [next, value?.[1]]))}<span aria-hidden="true">–</span>${numeric(value?.[1], next => change(param.key, [value?.[0], next]))}</div>`;
    if (param.type === 'select') return html`<select value=${value} onChange=${e => change(param.key, e.target.value)}>${(param.options || []).map(option => html`<option value=${option.value}>${option.label}</option>`)}</select>`;
    if (param.type === 'vector') return html`<input type="text" inputmode="numeric" value=${value} placeholder=${(param.default || []).join(',')} onInput=${e => change(param.key, e.target.value)}/>`;
    return null;
  };

  return html`<div class="params-box">
    <div class="params-head"><div><span class="field-label">训练参数</span><small>默认使用配方推荐值；改动随实验保存，并参与短试跑匹配。</small></div><span class="params-count">${Object.keys(overrides || {}).length} / ${total} 项已修改</span></div>
    <div class="param-groups">${schema.groups.map(group => html`<details class="param-group" open=${true} key=${group.id}><summary><span>${group.title}</span><small>${group.params.length} 项</small></summary><div class="param-grid">${group.params.map(param => html`<label class="advanced-field param-field"><span>${param.label}${errors[param.key] && html`<i class="custom-mark"/>`}</span>${control(param)}<small>${param.help}</small>${errors[param.key] && html`<small class="param-error" role="alert">${errors[param.key]}</small>`}</label>`)}</div></details>`)}</div>
    <div class="advanced-bottom"><span>修改 ${Object.keys(overrides || {}).length} 项 · 共 ${total} 项</span><button class="text-button" type="button" onClick=${reset}>恢复默认</button></div>
  </div>`;
}
