  // Presentation only: the canonical model still owns validation and storage.
  const pack=window.ocfStagedPtBrAffirmations;
  let displayLines=data.lines;
  if(pack!==undefined){
    if(document.documentElement.lang!=='pt-BR' || pack.locale!=='pt-BR' ||
       pack.status!=='draft-not-enabled' || !Array.isArray(pack.lines) ||
       pack.lines.length!==data.lines.length) throw Error('Invalid Brazilian Portuguese affirmation overlay.');
    displayLines=data.lines.map((row,i)=>{
      const local=pack.lines[i];
      if(!local || local.id!==row.id || local.category!==row.category ||
         local.archived!==row.archived || local.subtopic!==row.subtopic || typeof local.text!=='string' ||
         !local.text.trim() || local.text.length>1000 || /[\u0000-\u001f\u007f]/u.test(local.text))
        throw Error('Invalid Brazilian Portuguese affirmation display row.');
      return {...row,text:local.text};
    });
  }
