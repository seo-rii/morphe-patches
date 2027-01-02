package app.morphe.patches.shared.misc.wireguard

import app.morphe.patches.music.misc.proxy.networkProxyPatch as musicNetworkProxyPatch
import app.morphe.patches.music.misc.wireguard.wireGuardProxyPatch as musicWireGuardPatch
import app.morphe.patches.youtube.misc.proxy.networkProxyPatch as youtubeNetworkProxyPatch
import app.morphe.patches.youtube.misc.wireguard.wireGuardProxyPatch as youtubeWireGuardPatch
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotEquals
import kotlin.test.assertTrue

class WireGuardPatchMetadataTest {
    @Test
    fun `both apps include distinct default-selected patches with app-local dependency graphs`() {
        assertTrue(youtubeWireGuardPatch.default)
        assertTrue(musicWireGuardPatch.default)
        assertTrue(youtubeNetworkProxyPatch.default)
        assertTrue(musicNetworkProxyPatch.default)
        assertEquals("WireGuard proxy (experimental)", youtubeWireGuardPatch.name)
        assertEquals(youtubeWireGuardPatch.name, musicWireGuardPatch.name)
        assertNotEquals(youtubeWireGuardPatch, musicWireGuardPatch)
        assertEquals(setOf(youtubeNetworkProxyPatch), youtubeWireGuardPatch.dependencies)
        assertEquals(setOf(musicNetworkProxyPatch), musicWireGuardPatch.dependencies)
    }

    @Test
    fun `music does not inherit YouTube package or app targets`() {
        assertEquals("com.google.android.youtube",
            youtubeWireGuardPatch.compatibility!!.single().packageName)
        val music = musicWireGuardPatch.compatibility!!.single()
        assertEquals("com.google.android.apps.youtube.music", music.packageName)
        assertEquals(
            mapOf<String?, Int?>("9.15.51" to 26, "9.35.54" to 26, "9.40.51" to 26),
            music.targets.filterNot { it.isExperimental }.associate { it.version to it.minSdk },
        )
        assertEquals(
            mapOf<String?, Int?>("9.44.56" to 26, "9.50.51" to 28, "9.51.51" to 28),
            music.targets.filter { it.isExperimental }.associate { it.version to it.minSdk },
        )
    }
}
