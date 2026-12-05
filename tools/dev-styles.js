(() => {
 const POLL_INTERVAL = 1000;
 let version = document.currentScript.dataset.version;

 function swapStylesheet(link, nextVersion) {
  const url = new URL(link.href);
  if (url.origin !== location.origin) return Promise.resolve();
  const replacement = link.cloneNode();
  url.searchParams.set('dev-style', nextVersion);
  replacement.href = url.href;
  return new Promise((resolve, reject) => {
   replacement.onload = () => { link.remove(); resolve(); };
   replacement.onerror = () => {
    replacement.remove();
    reject(new Error(`Could not update ${url.pathname}`));
   };
   link.after(replacement);
  });
 }

 async function checkStyles() {
  try {
   if (document.hidden) return;
   const response = await fetch('/__dev/styles', {cache: 'no-store'});
   if (!response.ok) throw new Error(`Styles check returned ${response.status}`);
   const nextVersion = await response.text();
   if (nextVersion === version) return;
   const stylesheets = document.querySelectorAll('link[rel="stylesheet"]');
   const updates = await Promise.allSettled([...stylesheets].map(link => swapStylesheet(link, nextVersion)));
   const failed = updates.find(result => result.status === 'rejected');
   if (failed) throw failed.reason;
   version = nextVersion;
  } catch (error) {
   console.debug('Local style updates will retry:', error);
  } finally {
   setTimeout(checkStyles, POLL_INTERVAL);
  }
 }

 setTimeout(checkStyles, POLL_INTERVAL);
})();
