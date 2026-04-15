function debounce(fn,delay){
    let timer=null
    return function(...args)
    {
        if(timer)clearTimeout(timer)
        timer=setTimeout(()=>{
            fn.apply(this,args)
        },delay)
    }
}

function save(fn,delay){
    let timer=null
    return function(...args)
    {
        if(timer)return 
        timer=setTimeout(()=>{
            fn.apply(this,args)
            timer=null
        },delay)
        
    }
}
