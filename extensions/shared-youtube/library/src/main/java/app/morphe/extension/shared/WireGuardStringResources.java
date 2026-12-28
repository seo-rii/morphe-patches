// SPDX-License-Identifier: GPL-3.0-only
// See the included NOTICE file for additional GPLv3 Section 7 requirements.

package app.morphe.extension.shared;

import android.content.Context;

/** Reads settings strings using the Activity's locale and Morphe's translation assets. */
public final class WireGuardStringResources {
    private WireGuardStringResources() {}

    public static String getString(Context context, String key) {
        String translation = StringRef.getTranslation(context, key);
        return translation != null ? translation : context.getString(
                ResourceUtils.getIdentifierOrThrow(context, ResourceType.STRING, key));
    }
}
