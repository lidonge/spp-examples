import java.nio.file.*; import java.security.*;
public class Keys { public static void main(String[] a) throws Exception { var k=KeyPairGenerator.getInstance("Ed25519").generateKeyPair(); Files.write(Path.of(a[0]+"/private.der"),k.getPrivate().getEncoded()); Files.write(Path.of(a[0]+"/public.der"),k.getPublic().getEncoded()); } }
