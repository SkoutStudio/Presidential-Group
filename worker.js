const MAIN = "presidentialgroup.gr";
const REDIRECT = new Set(["www.presidentialgroup.gr", "presidential-group.skoutioannis.workers.dev"]);
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (REDIRECT.has(url.hostname)) {
      url.protocol = "https:"; url.hostname = MAIN; url.port = "";
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  }
};
