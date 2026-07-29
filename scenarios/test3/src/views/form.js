const { page, escapeHtml } = require('./layout');

function textField(label, name, value, { hint = '', type = 'text', required = false } = {}) {
  return `<div>
    <label for="f-${name}">${escapeHtml(label)}${required ? '' : ' <span class="hint">(optional)</span>'}${
    hint ? ` <span class="hint">${escapeHtml(hint)}</span>` : ''
  }</label>
    <input id="f-${name}" name="${name}" type="${type}" value="${escapeHtml(value || '')}"${
    required ? ' required' : ''
  } />
  </div>`;
}

module.exports = function formPage({ mode = 'create', values = {}, errors = [] }) {
  const isEdit = mode === 'edit';
  const heading = isEdit ? 'Edit your profile' : 'Create your profile';
  const action = isEdit ? `/p/${escapeHtml(values.slug)}/edit` : '/new';
  const backHref = isEdit ? `/p/${escapeHtml(values.slug)}` : '/';

  const errorList = errors.length
    ? `<ul class="errors">${errors.map((e) => `<li>${escapeHtml(e)}</li>`).join('')}</ul>`
    : '';

  const body = `<div class="wrap">
    <a class="back" href="${backHref}">← Back</a>
    <h1>${escapeHtml(heading)}</h1>
    <p class="sub">Tell the neighborhood who you are.</p>
    ${errorList}
    <form class="form" method="post" action="${action}">
      ${textField('Display name', 'name', values.name, { required: true })}
      <div>
        <label for="f-bio">Short bio <span class="hint">(a sentence or two)</span></label>
        <textarea id="f-bio" name="bio" maxlength="280" required>${escapeHtml(values.bio || '')}</textarea>
      </div>
      ${textField('Website', 'website', values.website, { type: 'url', hint: 'https://…' })}
      ${textField('Category', 'category', values.category)}
      ${textField('Location', 'city', values.city)}
      <div class="actions">
        <button class="btn" type="submit">${isEdit ? 'Save changes' : 'Create profile'}</button>
        <a class="btn ghost" href="${backHref}">Cancel</a>
      </div>
    </form>
  </div>`;

  return page(`${heading} — Neighborly`, body);
};
