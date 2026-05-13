async function enviarMensagem(){

    const input = document.getElementById('mensagem')
    const mensagem = input.value
    const chat = document.getElementById('chat-box')

    chat.innerHTML += `
        <div class="user-msg">
            ${mensagem}
        </div>
    `

    const resposta = await fetch('/perguntar', {
        method:'POST',
        headers:{
            'Content-Type':'application/json'
        },
        body:JSON.stringify({
            mensagem:mensagem
        })
    })

    const dados = await resposta.json()

    chat.innerHTML += `
        <div class="bot-msg">
            ${dados.resposta}
        </div>
    `

    input.value = ''
}
