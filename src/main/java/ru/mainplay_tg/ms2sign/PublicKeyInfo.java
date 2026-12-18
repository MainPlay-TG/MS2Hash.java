package ru.mainplay_tg.ms2sign;

import java.net.URI;
import java.net.URISyntaxException;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.UUID;
import ru.mainplay_tg.Util;

public class PublicKeyInfo {
  public byte[] uuid;
  public byte[] pubBytes;
  public String alias;

  public PublicKeyInfo(byte[] uuid, byte[] pubBytes, String alias) {
    if (uuid == null || uuid.length != 16) {
      throw new IllegalArgumentException("UUID must be exactly 16 bytes");
    }
    if (pubBytes == null || pubBytes.length != 32) {
      throw new IllegalArgumentException("Ed25519 public key must be exactly 32 bytes");
    }
    this.uuid = uuid.clone();
    this.pubBytes = pubBytes.clone();
    this.alias = alias;
  }

  public static PublicKeyInfo parseUrl(String url, boolean parseAlias) throws URISyntaxException {
    URI uri;
    try {
      uri = new URI(url);
    } catch (NullPointerException | URISyntaxException e) {
      throw new URISyntaxException(String.valueOf(url), "Invalid MS2Sign public-key URI");
    }
    // Проверить схему
    if (!"ms2sign".equalsIgnoreCase(uri.getScheme())) {
      throw new URISyntaxException(url, "Invalid scheme. Expected 'ms2sign'.");
    }
    // Проверить путь
    String path = uri.getPath();
    if (path == null) {
      throw new URISyntaxException(url, "Path is missing");
    }
    String[] pathParts = path.substring(1).split("/");
    if (pathParts.length != 3 || !"pubkey".equals(pathParts[0])) {
      throw new URISyntaxException(url, "Invalid path structure. Expected /pubkey/{uuid}/{pubKey}");
    }
    // Получить UUID
    byte[] uuid = Util.uuidToBytes(UUID.fromString(pathParts[1]));
    // Получить публичный ключ
    byte[] pubBytes = Base64.getUrlDecoder().decode(pathParts[2]);
    if (pubBytes.length != 32) {
      throw new URISyntaxException(url, "Decoded pubKey length is not 32 bytes");
    }
    // Получить алиас
    String alias = null;
    if (parseAlias) {
      String query = uri.getRawQuery();
      if (query != null) {
        for (String parameter : query.split("&")) {
          int separator = parameter.indexOf('=');
          String name = separator < 0 ? parameter : parameter.substring(0, separator);
          if ("alias".equals(URLDecoder.decode(name, StandardCharsets.UTF_8))) {
            alias = URLDecoder.decode(
                separator < 0 ? "" : parameter.substring(separator + 1),
                StandardCharsets.UTF_8);
            break;
          }
        }
      }
    }
    return new PublicKeyInfo(uuid, pubBytes, alias);
  }

  public String exportUrl() {
    StringBuilder sb = new StringBuilder()
        .append("ms2sign:/pubkey/")
        .append(Util.uuidFromBytes(uuid).toString())
        .append("/")
        .append(Base64.getUrlEncoder()
            .withoutPadding()
            .encodeToString(pubBytes));
    if (alias != null && !alias.isEmpty()) {
      sb.append("?alias=");
      sb.append(URLEncoder.encode(alias, StandardCharsets.UTF_8));
    }
    return sb.toString();
  }

  public UUID uuidObj() {
    return Util.uuidFromBytes(uuid);
  }
}