/* Device-local optional reflection; no requests, personal URLs or automatic actions. */
(() => {
  'use strict';
  const root=document.querySelector('[data-affirmations-view]'); if(!root)return;
  const model=window.ocfAffirmationsState;
  const locale=root.dataset.affirmationsLocale;
  const data=model.localizedDisplay(locale,window.ocfAffirmationsLocaleProjection);
  if(!data){
    root.querySelector('[data-affirmation-status]').textContent=locale==='es'
      ?'No se pudieron cargar las afirmaciones en español.'
      :'Não foi possível carregar as afirmações em português.';
    return;
  }
  const labels={
    "Only saved in this browser. Private backups can contain this personal text. You choose whether to include a line in My Morning.": ["Solo se guarda en este navegador. Las copias de seguridad privadas pueden incluir este texto personal. Tú decides si quieres añadir la afirmación a Mi mañana.", "Salva somente neste navegador. Backups privados podem conter este texto pessoal. Você decide se quer incluir a afirmação em Minha manhã."],
    "Saved local data changed in another tab. Reopen the editor before saving.": ["Los datos guardados cambiaron en otra pestaña. Vuelve a abrir el editor antes de guardar.", "Os dados salvos mudaram em outra aba. Reabra o editor antes de salvar."],
    "Saved local data changed in another tab. The unsaved editor was closed.": ["Los datos guardados cambiaron en otra pestaña. El editor se cerró sin guardar.", "Os dados salvos mudaram em outra aba. O editor foi fechado sem salvar."],
    "Your line is available on this page only; it was not saved in this browser.": ["Tu afirmación solo está disponible en esta página; no se guardó en el navegador.", "Sua afirmação está disponível apenas nesta página; não foi salva no navegador."],
    "Your line is saved. ": ["Se guardó tu afirmación. ", "Sua afirmação foi salva. "],
    "It is in My Morning.": ["Está en Mi mañana.", "Está em Minha manhã."],
    "It is in your library.": ["Está en tu biblioteca.", "Está na sua biblioteca."],
    "Remove this custom line and its My Morning favorite? Export a private backup first to keep a copy.": ["¿Eliminar esta afirmación personal y quitarla de los favoritos de Mi mañana? Si quieres conservar una copia, exporta primero una copia de seguridad privada.", "Remover esta afirmação pessoal e tirá-la dos favoritos de Minha manhã? Se quiser guardar uma cópia, exporte antes um backup privado."],
    "Custom line removed.": ["Afirmación personal eliminada.", "Afirmação pessoal removida."],
    "Archived starter": ["Ejemplo inicial archivado", "Exemplo inicial arquivado"],
    "Archived line": ["Afirmación archivada", "Afirmação arquivada"],
    "My own line": ["Mi afirmación", "Minha afirmação"],

    "Manage favorites": ["Gestionar favoritos", "Gerenciar favoritos"],
    "Done managing favorites": ["Terminar de gestionar favoritos", "Concluir gerenciamento de favoritos"],
    "Save to My Morning": ["Guardar en Mi mañana", "Salvar em Minha manhã"],
    "Remove from My Morning": ["Quitar de Mi mañana", "Remover de Minha manhã"],
    "Favorite": ["Favorito", "Favorito"],
    "Edit": ["Editar", "Editar"],
    "Remove": ["Eliminar", "Remover"],
    "Clear filters": ["Borrar filtros", "Limpar filtros"],
    "Filter category": ["Filtrar por categoría", "Filtrar por categoria"],
    "Collection": ["Colección", "Coleção"],
    "Public library only": ["Solo biblioteca pública", "Somente biblioteca pública"],
    "Current library & my lines": ["Biblioteca actual y mis afirmaciones", "Biblioteca atual e minhas afirmações"],
    "Archived lines / original starters": ["Afirmaciones archivadas y ejemplos iniciales", "Afirmações arquivadas e exemplos iniciais"],
    "My own lines": ["Mis afirmaciones", "Minhas afirmações"],
    "All, including archive": ["Todas, incluido el archivo", "Todas, incluindo as arquivadas"],
    "Original starters remain available here and in saved favorites.": ["Los ejemplos iniciales siguen disponibles aquí y en tus favoritos.", "Os exemplos iniciais continuam disponíveis aqui e nos seus favoritos."],
    "Category": ["Categoría", "Categoria"],
    "My affirmation (up to 500 characters)": ["Mi afirmación (hasta 500 caracteres)", "Minha afirmação (até 500 caracteres)"],
    "Add my own line": ["Añadir mi propia afirmación", "Adicionar minha própria afirmação"],
    "Edit my line": ["Editar mi afirmación", "Editar minha afirmação"],
    "Save straight to My Morning": ["Guardar directamente en Mi mañana", "Salvar diretamente em Minha manhã"],
    "Cancel": ["Cancelar", "Cancelar"],
    "Save line": ["Guardar afirmación", "Salvar afirmação"],
    "Nothing changes until you save.": ["No se cambia nada hasta que guardes.", "Nada muda até você salvar."],
    "Removed from My Morning.": ["Se quitó de Mi mañana.", "Removida de Minha manhã."],
    "Saved to My Morning in this browser.": ["Se guardó en Mi mañana en este navegador.", "Salva em Minha manhã neste navegador."],
    "Selected for this page only; not saved in this browser.": ["Se seleccionó solo para esta página; no se guardó en el navegador.", "Selecionada só para esta página; não foi salva no navegador."],
    "Removed on this page only; the browser copy may remain.": ["Se quitó solo de esta página; la copia del navegador puede seguir ahí.", "Removida só desta página; a cópia no navegador pode permanecer."],
    "Your morning affirmation list is empty. Choose hearts in the library or add a line of your own.": ["Tu lista de afirmaciones de la mañana está vacía. Marca corazones en la biblioteca o añade tu propia afirmación.", "Sua lista de afirmações da manhã está vazia. Marque corações na biblioteca ou adicione uma afirmação sua."],
    "No lines match. Try another word or clear the filters.": ["No hay coincidencias. Prueba con otra palabra o borra los filtros.", "Nenhuma afirmação encontrada. Tente outra palavra ou limpe os filtros."],
  };
  const t=label=>locale==='es'?(labels[label]?.[0]??label):locale==='pt-BR'?(labels[label]?.[1]??label):label;
  const chooseCopy=(en,es,pt)=>locale==='es'?es:locale==='pt-BR'?pt:en;
  const number=n=>locale==='es'||locale==='pt-BR'?new Intl.NumberFormat(locale).format(n):String(n);
  const moreCopy=n=>chooseCopy('Show '+n+' more lines','Mostrar '+number(n)+' afirmaciones más','Mostrar mais '+number(n)+' afirmações');
  const totalCopy=(n,morning)=>morning
    ?chooseCopy(n+' saved '+(n===1?'line':'lines')+' on this device',number(n)+(n===1?' afirmación guardada en este dispositivo':' afirmaciones guardadas en este dispositivo'),number(n)+(n===1?' afirmação salva neste dispositivo':' afirmações salvas neste dispositivo'))
    :chooseCopy(n+' matching lines',number(n)+(n===1?' afirmación encontrada':' afirmaciones encontradas'),number(n)+(n===1?' afirmação encontrada':' afirmações encontradas'));
  const node=(tag,text,parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;parent?.append(n);return n;};
  const button=(text,parent,action)=>{const b=node('button',text,parent);b.type='button';b.addEventListener('click',action);return b;};
  let started=false;
  function start() {
    if(started||!window.ocfPrivateLibrary)return; started=true;
    const {store,refresh:refreshPrivate}=window.ocfPrivateLibrary;
    const morning=root.dataset.affirmationsView==='morning';
    const list=root.querySelector('[data-affirmation-list]'), status=root.querySelector('[data-affirmation-status]'), count=root.querySelector('[data-affirmation-count]');
    count.setAttribute('role','status');count.tabIndex=-1;
    const PAGE=50;let visible=PAGE;
    const more=button(moreCopy(PAGE),list.parentElement,()=>{const before=visible;visible+=PAGE;render();const next=list.children[before]?.querySelector('.affirmation-text');if(next){next.tabIndex=-1;next.focus({preventScroll:true});}else status.focus();});more.hidden=true;list.after(more);
    const search=root.querySelector('[data-affirmation-search]'), category=root.querySelector('[data-affirmation-category]');
    let collection=null, collectionHelp=null;
    if(!morning && data.lines.some(item=>item.archived)){
      const label=node('label',t("Collection"),category.parentElement.parentElement);collection=node('select',undefined,label);collection.setAttribute('aria-label',t("Collection"));
      for(const [value,text] of [['public',t("Public library only")],['current',t("Current library & my lines")],['archive',t("Archived lines / original starters")],['custom',t("My own lines")],['all',t("All, including archive")]])node('option',text,collection).value=value;
      collectionHelp=node('p',t("Original starters remain available here and in saved favorites."),root.querySelector('[data-affirmation-controls]'));collectionHelp.className='affirmation-help';collectionHelp.hidden=true;
    }
    const add=root.querySelector('[data-affirmation-add]');
    if(locale==='es'||locale==='pt-BR') add.textContent=t('Add my own line');
    let managing=false;
    if(morning){
      list.id='morning-affirmations';add.hidden=true;
      const manage=button(t("Manage favorites"),add.parentElement,()=>{managing=!managing;add.hidden=!managing;manage.textContent=managing?t("Done managing favorites"):t("Manage favorites");manage.setAttribute('aria-expanded',String(managing));render();});
      manage.setAttribute('aria-expanded','false');manage.setAttribute('aria-controls',list.id);add.before(manage);
    }

    const dialog=node('dialog',undefined,document.body);dialog.className='affirmation-dialog';dialog.setAttribute('aria-labelledby','affirmation-editor-title');
    const form=node('form',undefined,dialog), title=node('h2',t("Add my own line"),form);title.id='affirmation-editor-title';
    const label=node('label',t("My affirmation (up to 500 characters)"),form), text=node('textarea',undefined,label);text.maxLength=500;text.required=true;
    const catLabel=node('label',t("Category"),form), cat=node('select',undefined,catLabel);cat.setAttribute('aria-label',t("Category"));
    for(const [id,label] of Object.entries(data.categories)){node('option',label,cat).value=id;if(category)node('option',label,category).value=id;}
    const favoriteLabel=node('label',undefined,form);favoriteLabel.className='affirmation-check';const favorite=node('input',undefined,favoriteLabel);favorite.type='checkbox';node('span',t("Save straight to My Morning"),favoriteLabel);
    node('p',t("Only saved in this browser. Private backups can contain this personal text. You choose whether to include a line in My Morning."),form);
    const editorStatus=node('p','',form);editorStatus.setAttribute('role','status');
    const actions=node('div',undefined,form);actions.className='affirmation-actions';
    let original=null, epoch=null, opener=null, originalFavorite=false;
    function close(){dialog.close();if(opener?.isConnected)opener.focus();else status.focus();}
    button(t("Cancel"),actions,close);const save=node('button',t("Save line"),actions);save.type='submit';
    function edit(item,trigger){
      original=item?{...item}:null;epoch=store.affirmationConfig()?.epoch??null;opener=trigger;
      title.textContent=item?t("Edit my line"):t("Add my own line");text.value=item?.text||'';cat.value=item?.category||Object.keys(data.categories)[0];
      favorite.checked=item?store.readAffirmations().favorites.includes(item.id):morning;originalFavorite=favorite.checked;editorStatus.textContent=t("Nothing changes until you save.");
      dialog.showModal();text.focus();
    }
    let lastMessage='';
    const say=message=>{lastMessage=message;status.textContent=[message,store.warning].filter(Boolean).join(' ');};
    function act(action){try{const message=action();say(message);render();refreshPrivate();}catch(error){say(error.message);}}
    add.addEventListener('click',()=>edit(null,add));
    dialog.addEventListener('cancel',event=>{event.preventDefault();close();});
    form.addEventListener('submit',event=>{
      event.preventDefault();
      try {
        const item={id:original?.id||`custom:${crypto.randomUUID()}`,text:text.value.trim(),category:cat.value};
        model.line(item);
        if((store.affirmationConfig()?.epoch??null)!==epoch)throw Error(t("Saved local data changed in another tab. Reopen the editor before saving."));
        if(!epoch)epoch=store.enableAffirmations().epoch;
        store.saveCustom(item,original,epoch);if(!original||favorite.checked!==originalFavorite)store.favoriteAffirmation(item.id,favorite.checked,epoch);
        if(collection&&!original)collection.value='custom';
        close();say(store.storage?t("Your line is saved. ")+(store.readAffirmations().favorites.includes(item.id)?t("It is in My Morning."):t("It is in your library.")):t("Your line is available on this page only; it was not saved in this browser."));render();refreshPrivate();
      }catch(error){editorStatus.textContent=error.message+' '+store.warning;}
    });
    function render(){
      const current=store.readAffirmations();
      if(collectionHelp)collectionHelp.hidden=collection.value!=='archive';
      const focused=document.activeElement, focusId=focused?.dataset.affirmationId, focusAction=focused?.dataset.action;
      list.replaceChildren();list.classList.toggle('morning-affirmation-list',morning&&!managing);
      const favoriteIds=new Set(current.favorites);
      const query=model.searchKey((search?.value||'').trim(),locale);
      const candidates=morning?[...data.lines,...current.custom]:[...current.custom,...data.lines];
      const items=candidates.filter(item=>(!morning||favoriteIds.has(item.id))&&(!collection||collection.value==='all'||(collection.value==='current'&&!item.archived)||(collection.value==='public'&&!item.archived&&!model.customId(item.id))||(collection.value==='archive'&&item.archived)||(collection.value==='custom'&&model.customId(item.id)))&&(!category?.value||item.category===category.value)&&(!query||model.searchKey(`${item.text} ${data.categories[item.category]} ${item.subtopic||''}`,locale).includes(query)));
      count.textContent=totalCopy(items.length,morning);
      if(!items.length)node('li',morning?t("Your morning affirmation list is empty. Choose hearts in the library or add a line of your own."):t("No lines match. Try another word or clear the filters."),list);
      more.hidden=items.length<=visible;
      if(!more.hidden)more.textContent=moreCopy(Math.min(PAGE,items.length-visible));
      if(items.length>visible)count.textContent+=chooseCopy(' · Showing '+visible,' · Se muestran '+number(visible),' · Exibindo '+number(visible));
      items.slice(0,visible).forEach(item=>{
        if(morning&&!managing){const row=node('li',undefined,list);row.className='morning-affirmation';node('p',item.text,row).className='affirmation-text';return;}
        const card=node('li',undefined,list);card.className='affirmation-card';card.dataset.affirmationId=item.id;
        node('p',item.text,card).className='affirmation-text';
        const categoryRow=node('p',undefined,card);categoryRow.className='affirmation-category';
        if(category){const choose=button(data.categories[item.category],categoryRow,()=>{category.value=item.category;visible=PAGE;render();count.focus();});choose.className='affirmation-category-filter';choose.setAttribute('aria-label',`${t("Filter category")}: ${data.categories[item.category]}`);}
        else node('span',data.categories[item.category],categoryRow);
        node('span',`${item.subtopic?' · '+item.subtopic:''}${item.archived?(item.id.startsWith('starter:')?' · '+t("Archived starter"):' · '+t("Archived line")):''}${model.customId(item.id)?' · '+t("My own line"):''}`,categoryRow);
        const actions=node('div',undefined,card);actions.className='affirmation-actions';const on=favoriteIds.has(item.id);
        const heart=button(on?'♥':'♡',actions,()=>{
          act(()=>{const state=store.readAffirmations();const selected=!state.favorites.includes(item.id);store.chooseAffirmationFavorite(item.id,selected);return store.storage?(selected?t("Saved to My Morning in this browser."):t("Removed from My Morning.")):(selected?t("Selected for this page only; not saved in this browser."):t("Removed on this page only; the browser copy may remain."));});
        });heart.className='affirmation-heart';heart.setAttribute('aria-pressed',String(on));heart.setAttribute('aria-label',`${t("Favorite")}: ${item.text}`);heart.title=on?t("Remove from My Morning"):t("Save to My Morning");heart.dataset.affirmationId=item.id;heart.dataset.action='favorite';
        if(model.customId(item.id)){
          const editButton=button(t("Edit"),actions,()=>edit(item,editButton));editButton.setAttribute('aria-label',`${t("Edit")}: ${item.text}`);editButton.dataset.affirmationId=item.id;editButton.dataset.action='edit';
          const remove=button(t("Remove"),actions,()=>act(()=>{const currentEpoch=store.affirmationConfig()?.epoch;if(!confirm(t("Remove this custom line and its My Morning favorite? Export a private backup first to keep a copy.")))return '';store.removeCustom(item,currentEpoch);return t("Custom line removed.");}));remove.setAttribute('aria-label',`${t("Remove")}: ${item.text}`);remove.dataset.affirmationId=item.id;remove.dataset.action='remove';
        }
      });
      if(focusId&&focused&&!focused.isConnected){const replacement=[...list.querySelectorAll('button')].find(b=>b.dataset.affirmationId===focusId&&b.dataset.action===focusAction);(replacement||status).focus({preventScroll:true});}
      if(dialog.open&&(store.affirmationConfig()?.epoch??null)!==epoch){close();say(t("Saved local data changed in another tab. The unsaved editor was closed."));}
    }
    collection?.addEventListener('change',()=>{visible=PAGE;render();});
    search?.addEventListener('input',()=>{visible=PAGE;render();});category?.addEventListener('change',()=>{visible=PAGE;render();});
    root.querySelector('[data-affirmation-clear]')?.addEventListener('click',()=>{search.value='';category.value='';if(collection)collection.value='public';visible=PAGE;render();search.focus();});
    document.addEventListener('ocf-private-library-change',()=>{render();if(store.warning)say(lastMessage);});
    window.addEventListener('popstate',()=>{if(dialog.open)close();render();});window.addEventListener('pageshow',()=>{if(dialog.open)close();render();});
    root.querySelector('[data-affirmation-controls]').hidden=false;render();say('');
  }
  document.addEventListener('ocf-private-library-ready',start);start();
})();
