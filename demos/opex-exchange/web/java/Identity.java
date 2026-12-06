package demo.opexweb;

import com.nimbusds.jose.JOSEObjectType;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.MACSigner;
import com.nimbusds.jose.crypto.MACVerifier;
import com.nimbusds.jose.crypto.RSASSAVerifier;
import com.nimbusds.jose.jwk.JWK;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import java.security.SecureRandom;
import java.util.Date;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;

/**
 * Who is calling. The exchange only needs a stable subject; everything else is display. Two implementations:
 * {@link Demo} (local testing, issues its own tokens) and {@link PlatformSso} (validates tokens issued by the platform).
 */
interface Identity {
    /** Authenticated caller. {@code subject} is the stable user id of the identity provider. */
    record User(String subject, String username, String email, String name) {}

    /** Returns the caller for a bearer access token, or null when the token is missing, invalid or expired. */
    User authenticate(String accessToken);

    /** Selected by IDENTITY=demo (default) or IDENTITY=platform. */
    static Identity fromEnvironment(String issuer) throws Exception {
        String mode = System.getenv().getOrDefault("IDENTITY", "demo");
        return mode.equals("platform") ? new PlatformSso(issuer) : new Demo(issuer);
    }

    /**
     * DEMO SHIM, for local testing only. Two preset users and a signed HS256 JWT (Nimbus JOSE) carrying the claims the OPEX web
     * client reads. It also plays the part of the OIDC token endpoint (password and refresh grants). There is no real identity service.
     */
    final class Demo implements Identity {
        static final Map<String, String> USERS = Map.of("alice@demo.local", "alice", "bob@demo.local", "bob");
        static final String PASSWORD = "demo";
        static final long ACCESS_MS = 30 * 60_000L, REFRESH_MS = 120 * 60_000L;
        private final MACSigner signer;
        private final MACVerifier verifier;
        private final String issuer;

        Demo(String issuer) throws Exception {
            byte[] secret = new byte[32];
            new SecureRandom().nextBytes(secret);
            this.signer = new MACSigner(secret);
            this.verifier = new MACVerifier(secret);
            this.issuer = issuer;
        }

        /** Password grant: returns the demo user name or null. */
        String check(String username, String password) {
            String u = USERS.get(String.valueOf(username).trim().toLowerCase());
            return u != null && PASSWORD.equals(password) ? u : null;
        }

        String issue(String type, long ttl, String user) throws Exception {
            return issueFor(type, ttl, user == null ? null : "demo-" + user, user);
        }

        /** Local session token for {@code subject} (null: the anonymous service token); {@code user} only feeds the display claims. */
        String issueFor(String type, long ttl, String subject, String user) throws Exception {
            long now = System.currentTimeMillis();
            JWTClaimsSet.Builder b = new JWTClaimsSet.Builder().issuer(issuer).issueTime(new Date(now)).expirationTime(new Date(now + ttl))
                    .claim("typ", type).claim("azp", "web-app").jwtID(HexFormat.of().formatHex(WebApp.randomBytes(8)));
            if (user != null) {
                String email = subject.startsWith("demo-") ? user + "@demo.local" : "", cap = Character.toUpperCase(user.charAt(0)) + user.substring(1);
                b.subject(subject).claim("preferred_username", email).claim("email", email).claim("email_verified", true)
                        .claim("emailVerified", true).claim("given_name", cap).claim("family_name", subject.startsWith("demo-") ? "Demo" : "").claim("name", subject.startsWith("demo-") ? cap + " Demo" : cap)
                        .claim("scope", "openid profile email").claim("realm_access", Map.of("roles", List.of("user")));
            } else {
                b.subject("service-account-web-app").claim("scope", "profile email");
            }
            SignedJWT jwt = new SignedJWT(new JWSHeader.Builder(JWSAlgorithm.HS256).type(JOSEObjectType.JWT).build(), b.build());
            jwt.sign(signer);
            return jwt.serialize();
        }

        JWTClaimsSet verify(String token, String type) {
            try {
                SignedJWT jwt = SignedJWT.parse(token);
                if (!jwt.verify(verifier)) return null;
                JWTClaimsSet c = jwt.getJWTClaimsSet();
                if (c.getExpirationTime() == null || c.getExpirationTime().before(new Date())) return null;
                if (!type.equals(c.getStringClaim("typ"))) return null;
                return c;
            } catch (Exception e) {
                return null;
            }
        }

        @Override public User authenticate(String token) {
            JWTClaimsSet c = verify(token, "Bearer");
            try {
                if (c == null || c.getSubject() == null || c.getSubject().startsWith("service-account")) return null;
                return new User(c.getSubject(), c.getStringClaim("preferred_username"), c.getStringClaim("email"), c.getStringClaim("name"));
            } catch (java.text.ParseException e) {
                return null;
            }
        }
    }

    /**
     * Sign-in through the website platform. The platform hands a short-lived RS256 JWT to {@code /sso}; {@link #verifyPlatformToken} checks it
     * once and the exchange then runs its own session (HS256 tokens from {@link #local}, same shape as the demo shim, refreshed by the
     * web client's normal refresh grant). Configuration: SSO_JWKS (the platform's public JWK set as JSON), SSO_ISSUER (expected iss) and
     * SSO_AUDIENCE (expected aud, default spp-demo-exchange). Platform token claims: iss, aud, sub (pseudonymous user id), exp, jti; the
     * header needs a kid that exists in the JWK set. Only local session tokens authenticate API calls; a platform token alone does not.
     */
    final class PlatformSso implements Identity {
        private final JWKSet keys;
        private final String issuer, audience;
        final Demo local;
        private final Map<String, Long> seen = new java.util.concurrent.ConcurrentHashMap<>();

        PlatformSso(String localIssuer) throws Exception {
            String jwks = System.getenv("SSO_JWKS");
            if (jwks == null || jwks.isBlank()) throw new IllegalStateException("IDENTITY=platform needs SSO_JWKS (the platform's public JWK set)");
            this.keys = JWKSet.parse(jwks);
            this.issuer = System.getenv("SSO_ISSUER");
            if (issuer == null || issuer.isBlank()) throw new IllegalStateException("IDENTITY=platform needs SSO_ISSUER");
            this.audience = System.getenv().getOrDefault("SSO_AUDIENCE", "spp-demo-exchange");
            this.local = new Demo(localIssuer);
        }

        @Override public User authenticate(String token) {
            JWTClaimsSet c = local.verify(token, "Bearer");
            try {
                if (c == null || c.getSubject() == null || c.getSubject().startsWith("service-account")) return null;
                return new User(c.getSubject(), c.getStringClaim("preferred_username"), c.getStringClaim("email"), c.getStringClaim("name"));
            } catch (java.text.ParseException e) {
                return null;
            }
        }

        /** The platform subject for a valid, unexpired, not yet used platform token, or null. Each token (jti) works once. */
        String verifyPlatformToken(String token) {
            try {
                SignedJWT jwt = SignedJWT.parse(token);
                if (!JWSAlgorithm.RS256.equals(jwt.getHeader().getAlgorithm())) return null;
                JWK key = keys.getKeyByKeyId(jwt.getHeader().getKeyID());
                if (!(key instanceof RSAKey rsa) || !jwt.verify(new RSASSAVerifier(rsa.toRSAPublicKey()))) return null;
                JWTClaimsSet c = jwt.getJWTClaimsSet();
                long now = System.currentTimeMillis();
                if (c.getExpirationTime() == null || c.getExpirationTime().getTime() < now || c.getSubject() == null || c.getJWTID() == null) return null;
                if (c.getExpirationTime().getTime() > now + 600_000L) return null; // hand-off tokens are short-lived by contract
                if (!issuer.equals(c.getIssuer()) || c.getAudience() == null || !c.getAudience().contains(audience)) return null;
                seen.values().removeIf(exp -> exp < now);
                if (seen.putIfAbsent(c.getJWTID(), c.getExpirationTime().getTime()) != null) return null;
                return c.getSubject();
            } catch (Exception e) {
                return null;
            }
        }
    }
}
