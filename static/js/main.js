doccument.addEventListener('DOMContenLoaded',function(){
    const alerts=doccument.querySelectorAll('.alert');
    alerts.forEach(function(alert){
        setTimeout(function (){
            alert.style.opacity='0';
            alert.style.transition='opacity 0.5s';
            setTimeout(() => alert.remove(),500);
        },3000);
    });
});