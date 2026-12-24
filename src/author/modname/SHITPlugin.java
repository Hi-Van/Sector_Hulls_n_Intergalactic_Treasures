package author.modname;

import com.fs.starfarer.api.BaseModPlugin;
import com.fs.starfarer.api.Global;
import org.dark.shaders.light.LightData;
import org.dark.shaders.util.ShaderLib;
import org.dark.shaders.util.TextureData;

public class SHITPlugin extends BaseModPlugin {

        public static boolean hasGraphicsLib;

        @Override
        public void onApplicationLoad() {
            hasGraphicsLib = Global.getSettings().getModManager().isModEnabled("shaderLib");

            if (hasGraphicsLib) {
                ShaderLib.init();
                LightData.readLightDataCSV("data/lights/SHIT_lights.csv");
                TextureData.readTextureDataCSV("data/lights/SHIT_textures.csv");
            }
        }

        // Test that the .jar is loaded and working, using the most obnoxious way possible.
        //throw new RuntimeException("Template mod loaded!\nRemove this crash in TemplateModPlugin.");
    }
