// Carrega as fontes do padrão. Cores e nome ficam em ../marca.ts.
import {loadFont as oswald} from '@remotion/google-fonts/Oswald';
import {loadFont as mono} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as inter} from '@remotion/google-fonts/Inter';
import {loadFont as serifa} from '@remotion/google-fonts/SourceSerif4';

oswald('normal', {weights: ['700'], subsets: ['latin']});
mono('normal', {weights: ['400'], subsets: ['latin']});
inter('normal', {weights: ['400', '700'], subsets: ['latin']});
serifa('normal', {weights: ['600'], subsets: ['latin']});

export const quadro = {largura: 1080, altura: 1920, fps: 30};
