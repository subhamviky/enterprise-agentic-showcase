// On every page: the banner's search button opens the site search.
for (const button of document.querySelectorAll('.sc-search'))
  button.addEventListener('click', () => document.querySelector('.md-search__button')?.click());
