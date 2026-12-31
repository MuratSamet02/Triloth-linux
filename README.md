# Triloth

## Kurulum
1. Bu klasörün içindekilerin tümünü depoya yükle (`.github` dahil). Eski `.github/workflows/triloth.yml` üzerine yazılır.
2. İmza anahtarı (bir kez, Codespaces terminalinde):
   `gpg --batch --passphrase "" --quick-gen-key "Triloth APT" ed25519 sign never`
   `gpg --armor --export-secret-keys "Triloth APT"`
   Çıktıyı Settings > Secrets and variables > Actions > `APT_GPG_KEY` olarak kaydet. Anahtarı kimseyle paylaşma.
3. Settings > Pages > Source: GitHub Actions. Settings > Environments > github-pages > etiketlere (v*) izin ver.

## Test
- Her `main` yüklemesi: paket doğrulama, BIOS, UEFI, Secure Boot açılışı. Hepsi geçerse `triloth-test-iso` çıkar.
- Elle (VirtualBox, boş sanal disk): kur, yeniden başlat, giriş yap; `cat /etc/os-release`, Görünüm > düzen değiştir ve geri al.
- Geçtiyse etiketi `testler/kurulum-onayi.txt` dosyasına ekle, sonra Releases'ten aynı etiketle yayın başlat.

## Aşama 2 elle testi (VirtualBox, boş 40 GB sanal disk)
1. "Diski sil" ile kur; şifrelemeli ve şifresiz ayrı ayrı dene.
2. `findmnt -t btrfs` çıktısında `@` ve `@home` görünmeli.
3. `sudo apt install hello` sonrası `sudo triloth-anlik liste` bir kayıt göstermeli.
4. Yeniden başlat > "Triloth: önceki duruma dön" > kaydı aç > `sudo triloth-anlik geri-don`.
5. Sıfırlamayı dene; kişisel dosyalar kalmalı.
6. Hazırda bekletme: Secure Boot kapalıyken dene (açıkken Linux çekirdeği engeller).

## Aşama 3 elle testi
1. `sudo ufw status`: etkin; yalnızca 1714:1764 açık.
2. Telefonu bağla. Kare kodla dosya gönder; pencereyi kapatınca 8765 listeden kalkmalı.
3. Gizlilik: kamerayı engelle/aç, mikrofonu sessize al, "kim kullanıyor" ekranını dene.
4. Güvenlik güncellemelerini aç: `apt-config dump | grep Unattended`.
5. Hata raporunda adın, IP ve MAC adresin görünmemeli; yine de göndermeden oku.
Not: Ekran paylaşımı (krfb) güvenlik duvarında kapalıdır; gerekirse portunu elle aç.

## Aşama 4 elle testi (4 GB sanal makine)
1. Özelleştirme: paneli üste al, "Varsayılana dön", oturumu aç; sonra "Son yedeğe dön".
2. Ayarları dışa aktar, rengi değiştir, içe aktar.
3. `zramctl` bir aygıt göstermeli; `balooctl6 status` kapalı olmalı (6 GB altı).
Ölçüm sınırları `ci/olcum-sinir.json` içinde; ilk başarılı derlemeden sonra gerçek değerlere göre daraltılmalı.
