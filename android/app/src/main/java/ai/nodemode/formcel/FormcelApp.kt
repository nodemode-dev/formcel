package ai.nodemode.formcel

import android.app.Application

class FormcelApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
