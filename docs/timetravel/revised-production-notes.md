# Revised production notes

The previous full draft was rejected and removed from the branch. The other earlier previews/Short are retained until the user asks for them to be removed.

## Requested tools — evaluated, not yet integrated or tested here

- [brag](https://github.com/latent-spaces/brag) is a workflow/agent skill for short launch videos and uses Hyperframes; it does not generate realistic 3D characters or natural human movement. It may help with the eventual editing/composition, but it cannot replace an animation engine. No brag-rendered video has been made here.
- [OmniVoice](https://github.com/k2-fsa/OmniVoice) provides speech generation and voice cloning/design. It needs model weights, normally downloaded from Hugging Face. This sandbox cannot access that host, so OmniVoice inference has not been run or verified here. Its README notes voice design is trained on English/Chinese and may be unstable in other languages; a consistent Hindi reference voice may be preferable. Reference audio should be used only with permission. Check model-weight licensing, including any commercial restrictions, separately from source-code licensing.
- [VoiceStudio](https://github.com/debpalash/voicestudio) is an application for speech workflows, with OmniVoice as a default engine, not an animation system. It has not been installed or tested here and also needs model access.

## Audio review

`audio/timetravel/preview/storytelling-multivoice.mp3` combines the existing Hindi narrator, Aarav, Anaya and Tiko preview tracks in that order. These tracks were generated with the session's speech service, **not** with OmniVoice or VoiceStudio. They are for voice/style review only.

`tools/generate_voice_omnivoice.py` includes provisional character presets, but its actual model inference and speaker consistency are untested. The user needs an environment with the model weights and sufficient resources for an OmniVoice/VoiceStudio-generated preview. More sophisticated animation is separately required before a replacement video can be produced. No new video should be rendered until the user approves an audio/animation preview.
