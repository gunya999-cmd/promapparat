// No receipt may be acknowledged until a durable delivery integration is configured.
export async function onRequestPost() {
  return new Response(JSON.stringify({ok:false,error:"Приём заявок через сайт пока недоступен. Отправьте письмо на info@promapparat.ru."}), {
    status:503,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store"}
  });
}
