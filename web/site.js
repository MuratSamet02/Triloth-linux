// Bağış bağlantın olunca buraya yaz; boşken düğme görünmez.
var BAGIS = "";
var depo = "https://github.com/" + location.hostname.split(".")[0] + "/" + (location.pathname.split("/")[1] || "Triloth-linux");
document.getElementById("indir").href = depo + "/releases/latest";
document.getElementById("hata").href = depo + "/issues/new?template=hata.md";
if (BAGIS) { var b = document.getElementById("bagis"); b.href = BAGIS; b.hidden = false; }
