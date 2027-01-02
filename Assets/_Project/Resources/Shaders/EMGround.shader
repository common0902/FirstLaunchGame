// 바닥·길 전용 셰이더. 그림의 밝기로 어두운 색과 밝은 색 사이를 골라 물들여 시간대(새벽·노을·달밤·그믐)를 만든다.
// 로비 풍경을 그린 도구(Tools/ArtGen/fog_paint/times.py의 tone)와 같은 식이다.
Shader "ElementMage/Ground"
{
    Properties
    {
        [PerRendererData] _MainTex ("Texture", 2D) = "white" {}
        [Toggle] _UseSpriteColor ("Use SpriteRenderer Color", Float) = 1
        _GradeDark ("Dark (sRGB)", Vector) = (0, 0, 0, 0)
        _GradeLight ("Light (sRGB)", Vector) = (1, 1, 1, 0)
        _Grade ("Amount", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "PreviewType" = "Plane" "CanUseSpriteAtlas" = "True" }
        Cull Off
        Lighting Off
        ZWrite Off
        ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha

        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"

            struct Attributes { float4 positionOS : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct Varyings { float4 positionCS : SV_POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };

            TEXTURE2D(_MainTex);
            SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float _UseSpriteColor;
                float4 _GradeDark;
                float4 _GradeLight;
                float _Grade;
            CBUFFER_END

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.color = v.color * lerp(float4(1, 1, 1, 1), unity_SpriteColor, _UseSpriteColor);
                o.uv = v.uv;
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                half4 tex = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.color;
                float3 c = tex.rgb;
            #ifndef UNITY_COLORSPACE_GAMMA
                c = LinearToSRGB(c);
            #endif
                float light = dot(c, float3(0.30, 0.59, 0.11));
                // 잿불처럼 진하고 따뜻한 빛은 덜 물든다
                float hot = saturate((c.r - c.b - 0.38) / 0.3) * saturate((c.r - 0.72) / 0.15);
                c = lerp(c, lerp(_GradeDark.rgb, _GradeLight.rgb, light), _Grade * (1 - 0.75 * hot));
            #ifndef UNITY_COLORSPACE_GAMMA
                c = SRGBToLinear(c);
            #endif
                return half4(c, tex.a);
            }
            ENDHLSL
        }
    }
}
