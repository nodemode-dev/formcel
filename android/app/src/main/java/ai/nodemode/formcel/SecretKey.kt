package ai.nodemode.formcel

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import java.security.SecureRandom
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.spec.GCMParameterSpec

object SecretKey {
    private const val STORE = "AndroidKeyStore"
    private const val ALIAS = "formcel-secrets"
    private const val PREFS = "formcel-secrets"
    private const val WRAPPED = "wrapped"
    private const val CIPHER = "AES/GCM/NoPadding"

    private fun keystoreKey(): javax.crypto.SecretKey {
        val store = KeyStore.getInstance(STORE).apply { load(null) }
        (store.getKey(ALIAS, null) as? javax.crypto.SecretKey)?.let { return it }
        val make = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, STORE)
        make.init(
            KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setKeySize(256)
                .build(),
        )
        return make.generateKey()
    }

    class Unavailable(message: String, cause: Throwable?) : Exception(message, cause)

    fun hex(context: Context): String = try {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val key = keystoreKey()
        val held = prefs.getString(WRAPPED, null)?.let { Base64.decode(it, Base64.NO_WRAP) }
        val data = if (held != null && held.size > 12) {
            Cipher.getInstance(CIPHER).run {
                init(Cipher.DECRYPT_MODE, key, GCMParameterSpec(128, held, 0, 12))
                doFinal(held, 12, held.size - 12)
            }
        } else {
            val fresh = ByteArray(32).also { SecureRandom().nextBytes(it) }
            val cipher = Cipher.getInstance(CIPHER).apply { init(Cipher.ENCRYPT_MODE, key) }
            val sealed = cipher.iv + cipher.doFinal(fresh)
            prefs.edit().putString(WRAPPED, Base64.encodeToString(sealed, Base64.NO_WRAP)).apply()
            fresh
        }
        data.joinToString("") { "%02x".format(it) }
    } catch (failure: Exception) {
        throw Unavailable("the Android Keystore could not give FormCel its secrets key (${failure.javaClass.simpleName}), so saved keys cannot be opened", failure)
    }
}
